# AI Knowledge Assistant

A full-stack Retrieval-Augmented Generation (RAG) app. Upload PDF or TXT documents, ask questions, and get answers based on your documents with source citations (file name and page).

Built with **FastAPI, ChromaDB, Gemini, React and SQLite**.

**Status:** runs locally. Not deployed. Single-user portfolio project.  
**Demo video:** [Watch the demo](https://youtu.be/OFXuALzNFIM)

## Screenshots

### App Overview
![Application overview](screenshots/app-overview.png)

### Document Upload
![Document upload](screenshots/document-upload.png)

### Answer with Source Citations
![RAG answer with source citations](screenshots/rag-answer-sources.png)

### Follow-up Question
![Conversation follow-up](screenshots/conversation-follow-up.png)

### Question the Documents Cannot Answer
![Unsupported question handling](screenshots/unsupported-question.png)

## Features

- PDF and TXT upload (10 MB limit)
- Page-aware PDF text extraction
- Structure-aware chunking (numbered sections, chapters, markdown headings, then paragraphs, then a recursive splitter as fallback)
- Gemini embeddings stored in ChromaDB, with semantic search
- Answers with source citations (document and page)
- Follow-up questions: the last two messages are used to rewrite a follow-up into a standalone question
- Optional filter to search a single document
- Refuses to answer when the documents do not contain the answer
- Conversations and messages saved in SQLite
- Gemini rate-limit (429) and unavailable (503) errors are retried with back-off (2s, then 4s), then a friendly error is shown
- Reviewed automated backend pytest suite and retrieval evaluation

## How It Works

```text
Upload -> Extract text -> Chunk -> Embed -> Store in ChromaDB

Question -> (rewrite if follow-up) -> Embed -> Retrieve top chunks
         -> Build context -> Gemini -> Answer + citations
```

The model receives only the retrieved chunks, not the whole document collection.

## Design Decisions

- **FastAPI:** request validation and automatic Swagger docs.
- **ChromaDB:** local persistent vector store, enough for a single-user app.
- **Gemini** for both embeddings (`gemini-embedding-001`) and answers (`gemini-3.5-flash-lite`).
- **Page-aware extraction:** PDFs are read page by page so each chunk keeps its page number for citations.
- **Conditional conversation context:** a follow-up is only rewritten when the model decides it depends on the previous messages.
- **Prompt safety:** the prompt tells the model to treat document text as evidence, not instructions. Prompt markers such as `--- END DOCUMENT CONTEXT ---` are stripped from documents and questions so they cannot close the context block early.
- **Retrieval improvements:** Hybrid search and reranking are not included yet. They will be considered based on evaluation results.

## Testing

### Automated tests (pytest)

The project includes a reviewed suite of 36 backend tests covering core application functionality.

Install the development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the tests from the project root:

```bash
python -m pytest beginner_tests/ -v
```

The tests use mocked Gemini API responses and isolated temporary storage, so they can run without making real Gemini API calls or modifying the project's normal local data.

**Latest result:** 36 passed.

### Retrieval evaluation

The project also includes retrieval evaluation code under `app/evaluation/`, separate from the automated pytest suite. The evaluation uses Precision@3, Recall@3 and MRR to assess retrieval quality.

The results below are an initial baseline from a small set of six queries (four answerable and two unanswerable) using local documents. They are not a broad benchmark, and the evaluation depends on document IDs from the local database.

| Metric | Result |
|---|---:|
| Average Precision@3 | 0.5833 |
| Average Recall@3 | 1.0000 |
| Average MRR | 1.0000 |

![Retrieval evaluation runner 1](screenshots/Retrieval%20evaluation%20runner1.png)
![Retrieval evaluation runner 2](screenshots/Retrieval%20evaluation%20runner2.png)
![Generation evaluation runner 1](screenshots/Generation%20evaluation%20runner1.png)
![Generation evaluation runner 2](screenshots/Generation%20evaluation%20runner2.png)
![Generation evaluation runner 3](screenshots/Generation%20evaluation%20runner3.png)
![Generation evaluation runner 4](screenshots/Generation%20evaluation%20runner4.png)

### Manual testing

I also tested by hand: upload validation (type, size, empty file), Gemini error handling, document filtering, persistence across a backend restart, and in the frontend: upload, chat and follow-ups, source display, deleting documents and conversations, browser refresh, and a production build.

## Tech Stack

- **Backend:** Python, FastAPI, Uvicorn, ChromaDB, PyMuPDF, LangChain Text Splitters, SQLite
- **AI:** Gemini API (embeddings and generation)
- **Frontend:** React, Vite, React Markdown, CSS
- **Testing:** pytest, httpx

## Project Structure

```text
ai-knowledge-assistant/
├── app/
│   ├── ingestion/        loader.py, chunker.py, indexer.py
│   ├── embeddings/       embedder.py
│   ├── vectorstore/      chroma.py
│   ├── retrieval/        retriever.py, contextualizer.py, context_builder.py
│   ├── generation/       generator.py
│   ├── evaluation/       retrieval evaluation code
│   ├── database.py
│   ├── gemini_service.py   error mapping and retries
│   ├── config.py
│   └── main.py
├── frontend/             React + Vite
├── beginner_tests/       reviewed backend pytest suite
├── screenshots/
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
└── README.md
```

## API

Endpoints for health check, document upload, listing, details and deletion, conversation creation, listing and deletion, message retrieval, chat, and retrieval inspection (`/evaluate/retrieval`).

Swagger UI when running locally: `http://127.0.0.1:8000/docs`

## Running Locally

Run all backend commands from the project root (the folder that contains `app/`).

```powershell
git clone https://github.com/Suprajaa2505/ai-knowledge-assistant.git
cd ai-knowledge-assistant
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

Start the backend:

```powershell
uvicorn app.main:app --reload
```

In a second terminal, start the frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL that Vite prints.

## Security and Data Handling

`.env`, `venv/`, `documents/`, `chroma_db/`, `app.db`, `frontend/node_modules/` and `frontend/dist/` are excluded from git. The API key is read from an environment variable.

The app has no authentication. Do not expose it publicly as it is, because anyone who can reach it could upload files and use your Gemini quota.

## Current Limitations

- Single user, no authentication
- Local SQLite and ChromaDB storage
- No OCR for scanned PDFs
- No hybrid search or reranking
- The evaluations are small
- The frontend has no automated tests, and its API address (`http://127.0.0.1:8000`) is hard-coded
- Not deployed

## Possible Next Steps

- Larger evaluation set, including real documents
- Hybrid search or reranking, if evaluation shows a need
- OCR for scanned documents
- Authentication
- Configurable API URL in the frontend, then deployment
- Run the tests automatically on every push (GitHub Actions)

## Notes

The automated test suite and evaluation code were developed with AI assistance. I reviewed the implementation, ran the tests and evaluations, and investigated the results.