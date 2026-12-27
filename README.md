# FinBase AI – Intelligent Financial Customer Support Assistant

FinBase AI is an intelligent financial customer support application that uses Retrieval-Augmented Generation (RAG) to answer questions about financial products and banking services using a provided financial knowledge base.

The application combines a React frontend, FastAPI backend, ChromaDB vector database, Sentence Transformers embeddings, and Google Gemini for answer generation.

## Features

- **AI-powered customer support:** Ask questions about financial products and services.
- **RAG architecture:** Retrieves relevant information from financial PDF documents before generating answers.
- **PDF knowledge ingestion:** Extracts, cleans, and chunks financial documents.
- **Semantic and hybrid retrieval:** Finds relevant document passages using semantic and keyword matching.
- **Source references:** Displays PDF filenames, page numbers, and sections.
- **Grounded responses:** Answers are restricted to retrieved knowledge-base information.
- **Unsupported-question handling:** Returns a predefined message when information is unavailable.
- **Interactive dashboard:** Modern React-based customer support interface.
- **Evaluation scripts:** Tests retrieval, answer generation, and unsupported-question handling.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js, Vite |
| Styling | CSS |
| Backend | Python, FastAPI |
| LLM | Google Gemini API |
| Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| PDF Processing | PyMuPDF |
| API Communication | Axios |

## Project Structure

```text
finbase-customer-support-assistant/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── evaluation/
│   │   └── main.py
│   │
│   ├── data/
│   │   ├── sample_1.pdf
│   │   ├── sample_2.pdf
│   │   ├── sample_3.pdf
│   │   ├── sample_4.pdf
│   │   ├── sample_5.pdf
│   │   └── sample_6.pdf
│   │
│   ├── tests/
│   ├── vector_store/
│   ├── build_vector_store.py
│   ├── test_rag.py
│   ├── test_rag_evaluation.py
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

## Knowledge Base

The application uses six financial PDF documents covering:

1. Fixed Deposits and Wealth Products
2. Payments, UPI and Refund Settlement
3. Credit Cards
4. Savings Accounts and Banking Operations
5. Personal Loans
6. KYC, Compliance and Security

## System Architecture

```text
User
  |
  v
React Frontend
  |
  v
FastAPI Backend
  |
  v
RAG Service
  |
  +----> Query Embedding
  |
  +----> ChromaDB Retrieval
  |
  +----> Relevant Document Chunks
  |
  v
Google Gemini
  |
  v
Grounded Answer + Source References
  |
  v
React Chat Interface
```

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Google Gemini API key
- Git

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd finbase-customer-support-assistant
```

### 2. Backend Setup

Open a terminal in the project root.

Create and activate a virtual environment:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

Navigate to the backend:

```powershell
cd backend
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the backend folder.

Add:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GEMINI_MODEL=gemini-3.1-flash-lite
```

Replace `YOUR_GEMINI_API_KEY` with your own API key.

Never upload your actual API key to GitHub.

### 4. Build the Vector Database

From the backend directory, execute:

```powershell
python build_vector_store.py
```

This processes the financial PDF documents, generates document embeddings, and stores them in ChromaDB.

### 5. Start the Backend

```powershell
python -m uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Frontend Setup

Open a second terminal:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Start the frontend:

```powershell
npm run dev
```

Open:

```text
http://localhost:5173
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/api/health` | Backend health check |
| POST | `/api/chat` | Submit a financial question |

### Example Chat Request

```json
{
  "question": "What is a fixed deposit?"
}
```

### Example Response Structure

```json
{
  "answer": "Answer generated using retrieved documents.",
  "sources": [
    {
      "source": "sample_1.pdf",
      "page": 1,
      "section": "Fixed Deposit Tenures",
      "snippet": "Relevant document passage"
    }
  ]
}
```

## RAG Implementation

The application follows these steps:

1. Extract text from financial PDF documents.
2. Clean and preprocess extracted text.
3. Split documents into meaningful chunks.
4. Generate embeddings using Sentence Transformers.
5. Store embeddings and metadata in ChromaDB.
6. Convert incoming user questions into embeddings.
7. Retrieve relevant document passages using hybrid retrieval.
8. Send retrieved evidence to Google Gemini.
9. Generate an answer using only the supplied evidence.
10. Return the answer with source references.

### Unsupported Questions

If the available knowledge base does not contain the requested information, the application returns:

> I couldn't find this information in the available FinBase knowledge base.

The system is designed to avoid inventing financial information or filling missing details with general knowledge.

## Testing and Evaluation

The backend includes scripts for testing individual components and the complete RAG pipeline.

Run the RAG test:

```powershell
python test_rag.py
```

Run the evaluation suite:

```powershell
python test_rag_evaluation.py
```

Additional scripts cover PDF extraction, chunking, embeddings, vector storage, and retrieval.

## Security Notes

- Store API keys in environment variables.
- Never commit `.env` files.
- Do not expose API credentials in frontend code.
- Keep generated vector database files out of public repositories unless intentionally required.

## Future Improvements

- Deploy the frontend and backend.
- Improve factual claim and citation validation.
- Add conversation history.
- Add automated evaluation for answer faithfulness.
- Improve PDF extraction and currency-symbol handling.
- Add authentication and user management.

## Author

**FinBase AI – Intelligent Financial Customer Support Assistant**

Developed as a Python Full Stack Developer assignment project.