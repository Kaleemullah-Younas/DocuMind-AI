"""
DocuMind AI - Intelligent Document Assistant
"""

import streamlit as st
import os
import tempfile
from pathlib import Path
from typing import List, Dict, Any, Iterable
import logging

# LangChain imports
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Document loaders
from langchain_community.document_loaders import (
    PyPDFLoader,
    CSVLoader,
    TextLoader,
    Docx2txtLoader,
    UnstructuredExcelLoader,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Core DocuMind Class
class DocuMindAI:
    def __init__(
        self,
        llm_model: str = "llama3.2",
        embedding_model: str = "mxbai-embed-large",
        persist_dir: str = "./chroma_db",
        top_k: int = 2,
    ):
        self.llm_model = llm_model
        self.embedding_model = embedding_model
        self.persist_dir = persist_dir
        self.top_k = top_k

        self.vectorstore = None
        self.retriever = None

        try:
            # Configure the local LLM; you can tweak params here to balance speed/quality
            self.llm = ChatOllama(
                model=llm_model,
                # temperature=0.2,           # predictable answers
                # num_ctx=4096,              # context window (depends on model)
                # keep_alive="5m",           # keep model warm
            )
            self.embeddings = OllamaEmbeddings(model=embedding_model)
            logger.info(f"Initialized with LLM: {llm_model}, Embeddings: {embedding_model}")
        except Exception as e:
            logger.error(f"Error initializing models: {e}")
            raise

    # -------- Document Loading --------
    def load_document(self, file_path: str, file_type: str) -> List[Document]:
        """Load a single document by type and enrich metadata for later source citations."""
        try:
            ext = file_type.lower()
            if ext == "pdf":
                loader = PyPDFLoader(file_path)
            elif ext == "csv":
                loader = CSVLoader(file_path)
            elif ext == "txt":
                loader = TextLoader(file_path, encoding="utf-8")
            elif ext in ["docx", "doc"]:
                loader = Docx2txtLoader(file_path)
            elif ext in ["xlsx", "xls"]:
                loader = UnstructuredExcelLoader(file_path)
            else:
                loader = TextLoader(file_path, encoding="utf-8")

            docs = loader.load()

            # Normalize/enrich metadata for better source display
            source_name = Path(file_path).name
            for d in docs:
                d.metadata["source_type"] = ext.upper()
                d.metadata["source_file"] = source_name
                # CSV loaders often include "row"; PDFs include "page"
                if "page" not in d.metadata:
                    # For non-PDF docs, page may not exist
                    d.metadata.setdefault("page", None)
                if "row" not in d.metadata:
                    d.metadata.setdefault("row", None)

            logger.info(f"Loaded {len(docs)} documents from {file_path}")
            return docs

        except Exception as e:
            logger.error(f"Error loading document {file_path}: {e}")
            return []

    # -------- Vectorization --------
    def process_documents(self, documents: List[Document]) -> None:
        """Split, embed, and index documents into Chroma; set up retriever."""
        if not documents:
            raise ValueError("No documents to process")

        # Tighter chunks for better retrieval + speed
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=900,
            chunk_overlap=150,
            length_function=len,
        )
        splits = splitter.split_documents(documents)
        logger.info(f"Split documents into {len(splits)} chunks")

        # Build vector store (persist for reuse)
        self.vectorstore = Chroma.from_documents(
            documents=splits,
            embedding=self.embeddings,
            persist_directory=self.persist_dir,
        )
        self.retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": self.top_k},
        )
        logger.info("Vector store created successfully")
        
    # -------- QA (Streaming) --------
    def _build_prompt(self) -> ChatPromptTemplate:
        template = """
You are DocuMind AI (Intelligent Document Assistant - User can ask questions from any uploaded document).
Make sure to answer in a polite, friendly, human-like and professional tone.
Use ONLY the provided context to answer the user's question.
Be specific, accurate, and cite relevant information from the context when possible.
If the information isn't available in the context, say: "This information is irrelevant from the document."

Context:
{context}

Question: {question}
"""
        return ChatPromptTemplate.from_template(template)

    def answer_question_stream(self, question: str) -> Dict[str, Any]:
        """
        Retrieve top chunks, stream the LLM answer, and return a generator + sources.
        Returns:
          {
            "stream": Iterable[str],
            "sources": List[str]
          }
        """
        if not self.retriever:
            return {
                "stream": iter(["⚠️ Please upload and process documents first."]),
                "sources": [],
            }

        try:
            relevant_docs = self.retriever.invoke(question)

            # Build concise context: join only the selected chunks
            context = "\n\n".join([doc.page_content for doc in relevant_docs])

            # Prepare friendly, constrained prompt
            prompt = self._build_prompt()

            # Compose chain with streaming output parser
            chain = prompt | self.llm | StrOutputParser()
            stream = chain.stream({"context": context, "question": question})

            # Build rich sources: file + (page if PDF) + (row if CSV)
            sources: List[str] = []
            for d in relevant_docs:
                file = d.metadata.get("source_file", "Unknown")
                page = d.metadata.get("page")
                row = d.metadata.get("row")
                if page not in (None, "N/A"):
                    tag = f"{file} (page {page})"
                elif row not in (None, "N/A"):
                    tag = f"{file} (row {row})"
                else:
                    tag = f"{file}"
                sources.append(tag)

            # De-duplicate while preserving order
            seen = set()
            unique_sources = [s for s in sources if not (s in seen or seen.add(s))]

            return {"stream": stream, "sources": unique_sources}

        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return {"stream": iter([f"Error: {str(e)}"]), "sources": []}

@st.cache_resource
def get_documind():
    return DocuMindAI()

# -----------------------------
# Streamlit App
# -----------------------------
def main():
    st.set_page_config(page_title="DocuMind AI", page_icon="🧠", layout="wide")

    # Header
    st.markdown(
        '<div style="font-size:3rem;font-weight:800;color:#1E88E5;text-align:center;">🧠 DocuMind AI</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="font-size:1.1rem;color:#666;text-align:center;margin-bottom:1.5rem;">Ask questions from your uploaded documents</div>',
        unsafe_allow_html=True,
    )

    # Initialize engine
    if "documind" not in st.session_state:
        with st.spinner("🚀 Initializing DocuMind AI..."):
            st.session_state.documind = get_documind()
        st.success("✅ DocuMind AI initialized!")

    # Upload
    st.header("📁 Upload Documents")
    uploaded_files = st.file_uploader(
        "Upload files",
        accept_multiple_files=True,
        type=["pdf", "csv", "txt", "docx", "doc", "xlsx", "xls"],
        help="You can select multiple files together.",
    )

    if uploaded_files:
        if st.button("🔄 Process Documents", type="primary"):
            progress = st.progress(0, text="Processing documents...")
            all_docs: List[Document] = []
            for idx, uf in enumerate(uploaded_files):
                with tempfile.NamedTemporaryFile(
                    delete=False, suffix=f".{uf.name.split('.')[-1]}"
                ) as tmp:
                    tmp.write(uf.getvalue())
                    fpath = tmp.name
                ext = uf.name.split(".")[-1]
                docs = st.session_state.documind.load_document(fpath, ext)
                all_docs.extend(docs)
                os.unlink(fpath)
                progress.progress(
                    int(((idx + 1) / len(uploaded_files)) * 100),
                    text=f"Processed {uf.name}",
                )

            if all_docs:
                with st.spinner("⚙️ Building vector index..."):
                    st.session_state.documind.process_documents(all_docs)
                    st.session_state.documents_processed = True
                st.success(f"🎉 Indexed {len(all_docs)} document sections!")

    # Chat
    st.header("💬 Chat with Documents")
    if hasattr(st.session_state, "documents_processed"):
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        # Render chat history
        for chat in st.session_state.chat_history:
            with st.chat_message("user"):
                st.write(chat["question"])
            with st.chat_message("assistant"):
                st.write(chat["answer"])
                if chat.get("sources"):
                    st.caption("📚 Sources: " + ", ".join(chat["sources"]))

        # Input
        if question := st.chat_input("Ask a question..."):
            # Add placeholder for this turn
            st.session_state.chat_history.append(
                {"question": question, "answer": "", "sources": []}
            )

            # User bubble
            with st.chat_message("user"):
                st.write(question)

            # Assistant bubble with streaming
            with st.chat_message("assistant"):
                with st.spinner("🤔 Thinking..."):
                    result = st.session_state.documind.answer_question_stream(question)
                    streamed_text = st.write_stream(result["stream"])
                if result["sources"]:
                    st.caption("📚 Sources: " + ", ".join(result["sources"]))

            # Save to history
            st.session_state.chat_history[-1] = {
                "question": question,
                "answer": streamed_text,
                "sources": result["sources"],
            }
    else:
        st.info("👆 Upload and process documents first to start chatting.")

if __name__ == "__main__":
    main()
