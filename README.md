# 🧠 DocuMind AI - Intelligent Document Assistant

DocuMind AI is a powerful, customizable local AI agent that can understand and answer questions from various document types including PDF, CSV, TXT, Word documents, and Excel files. Built with privacy in mind, it runs entirely on your local machine using Ollama models.

## ✨ Features

- **Multi-format Support**: PDF, CSV, TXT, DOCX, XLSX files
- **Local Processing**: Complete privacy - no data leaves your machine
- **Customizable Models**: Use different Ollama models for LLM and embeddings
- **Interactive Interface**: Beautiful Streamlit web interface
- **Smart Context**: Optimized prompts for different document types
- **Vector Search**: Advanced RAG (Retrieval Augmented Generation) capabilities
- **Chat History**: Persistent conversation memory during sessions

## 🚀 Quick Start

### Prerequisites

1. **Install Ollama**: Download and install from [ollama.ai](https://ollama.ai)
2. **Python 3.8+**: Make sure you have Python installed

### Step 1: Download Required Models

Open your terminal/command prompt and run:

```bash
# Download the language model (choose one)
ollama pull llama3.2        # Recommended - Fast and efficient
ollama pull llama3.1        # Alternative option
ollama pull mistral         # Lightweight option

# Download the embedding model
ollama pull mxbai-embed-large   # Recommended for best results
```

### Step 2: Install DocuMind AI

1. **Download or clone this repository**
2. **Open terminal in the project folder**
3. **Create a virtual environment** (recommended):
   ```bash
   python -m venv env
   
   # On Windows:
   env\Scripts\activate
   
   # On Mac/Linux:
   source env/bin/activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Step 3: Run DocuMind AI

```bash
streamlit run main.py
```

The application will open in your web browser at `http://localhost:8501`

## 📖 How to Use

### 1. Upload Documents
- Click "Choose files to upload" 
- Select one or more documents (PDF, CSV, TXT, DOCX, XLSX)
- Click "🔄 Process Documents" to analyze them

### 2. Configure Settings
Use the sidebar to:
- **Select LLM Model**: Choose your preferred language model
- **Select Embedding Model**: Choose embedding model for document processing
- **Document Type**: Select context type for optimized responses

### 3. Ask Questions
- Type your question in the chat box
- DocuMind AI will analyze your documents and provide accurate answers
- Use the sample questions for inspiration

## 🔧 Configuration Options

### Available Models

**Language Models (LLM):**
- `llama3.2` (Recommended) - Latest, most efficient
- `llama3.1` - Previous version, very capable
- `llama3` - Original version
- `mistral` - Lightweight alternative
- `codellama` - Best for code-related documents

**Embedding Models:**
- `mxbai-embed-large` (Recommended) - Best accuracy
- `nomic-embed-text` - Good alternative
- `all-minilm` - Fastest option

### Document Types
- **General**: Default setting for mixed content
- **Restaurant Reviews**: Optimized for review analysis
- **Technical Docs**: Best for technical documentation

## 💡 Example Use Cases

### Business Analytics
- Upload sales reports (CSV/Excel) and ask about trends
- Analyze customer feedback and reviews
- Generate insights from financial documents

### Research & Education  
- Upload research papers (PDF) and ask specific questions
- Summarize academic articles
- Extract key findings from multiple documents

### Technical Documentation
- Upload API docs and ask implementation questions
- Get explanations of complex technical concepts
- Find specific configuration examples

### Personal Documents
- Analyze personal financial statements
- Get insights from health reports
- Organize and query personal notes

## 🛠️ Troubleshooting

### Common Issues

**"Models not found" error:**
- Make sure Ollama is running: `ollama serve`
- Verify models are downloaded: `ollama list`
- Download required models using `ollama pull model-name`

**"Import errors" during installation:**
- Make sure you're using Python 3.8 or newer
- Try upgrading pip: `pip install --upgrade pip`
- Install in a fresh virtual environment

**Slow processing:**
- Use smaller documents for testing
- Try a lighter model like `mistral`
- Ensure your computer has enough RAM (8GB+ recommended)

**Documents not processing:**
- Check file format is supported
- Ensure files are not corrupted
- Try with a simple text file first

### Performance Tips

- **RAM**: 8GB minimum, 16GB+ recommended for large documents
- **Storage**: Vector database requires additional disk space
- **Models**: Lighter models process faster but may be less accurate

## 🔒 Privacy & Security

- **100% Local**: All processing happens on your machine
- **No Internet Required**: Once models are downloaded, works offline
- **No Data Sharing**: Your documents never leave your computer
- **Temporary Storage**: Uploaded files are processed in memory and cleaned up

## 🚀 Advanced Usage

### Custom Models
You can use any Ollama-compatible model by:
1. Downloading it with `ollama pull model-name`
2. Adding it to the dropdown options in the sidebar

### Batch Processing
For processing multiple document sets:
1. Upload and process first set of documents
2. Ask questions and get answers
3. Upload new documents to replace the knowledge base

### API Integration
The core DocuMindAI class can be imported and used in other Python projects:

```python
from main import DocuMindAI

# Initialize
agent = DocuMindAI(llm_model="llama3.2", embedding_model="mxbai-embed-large")

# Load documents
docs = agent.load_document("path/to/document.pdf", "pdf")
agent.process_documents(docs)

# Ask questions
answer = agent.answer_question("What is the main topic?")
print(answer)
```

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. **Report Bugs**: Open an issue with details about the problem
2. **Suggest Features**: Share ideas for new functionality  
3. **Add File Support**: Help add support for new document formats
4. **Improve UI**: Enhance the Streamlit interface
5. **Documentation**: Help improve this README

## 📝 License

This project is open source and available under the MIT License.

## 🆘 Support

- **Issues**: Report bugs or request features on GitHub
- **Documentation**: Check this README for common solutions
- **Community**: Join discussions in the Issues section

## 🔄 Updates

### Version 1.0.0
- Initial release with multi-format document support
- Streamlit web interface
- Configurable Ollama models
- Vector-based document search
- Chat interface with history

---

**Made with ❤️ for the open source community**

*Happy querying with DocuMind AI! 🧠✨*
