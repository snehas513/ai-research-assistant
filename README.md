
# AI Research Assistant

An AI-powered document question-answering application that allows users to upload PDF documents, ask natural-language questions, and receive context-aware answers grounded in the uploaded content.

The application uses Retrieval-Augmented Generation (RAG) to retrieve relevant document passages and generate answers using a locally hosted Large Language Model (LLM).

## Key Features

- PDF document upload and text extraction
- Text chunking and semantic embeddings
- Vector similarity search using PostgreSQL and pgvector
- Cross-encoder reranking for improved retrieval relevance
- Context-aware answers using a local LLM through Ollama
- Document summaries
- Conversational question answering with chat history
- Source citations with page references
- Answer and retrieval evaluation
- Flutter-based user interface

## Technology Stack

### Backend
- Python 3.12
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL
- pgvector

### AI / Machine Learning
- Sentence Transformers (`all-MiniLM-L6-v2`) for text embeddings
- Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) for reranking
- Ollama for local LLM inference
- Gemma 3 (4B) for answer generation

### Frontend
- Flutter
- Dart

### Infrastructure
- Docker
- Docker Compose


## Architecture

The application follows a Retrieval-Augmented Generation (RAG) pipeline.

1. **Document Upload:** Users upload PDF documents through the Flutter application.
2. **Text Extraction:** FastAPI extracts text and page information from PDFs using PyMuPDF.
3. **Chunking:** Extracted text is divided into smaller, overlapping chunks.
4. **Embedding Generation:** Sentence Transformers converts chunks into vector embeddings.
5. **Vector Storage:** PostgreSQL with pgvector stores document chunks and embeddings.
6. **Retrieval:** Relevant chunks are retrieved using cosine similarity.
7. **Reranking:** A Cross-Encoder reranks retrieved chunks based on query relevance.
8. **Answer Generation:** Retrieved context is passed to the local LLM through Ollama to generate grounded answers.
9. **Response:** Answers are returned with source citations and page references.

### High-Level Flow

Flutter Client → FastAPI Backend → PostgreSQL / pgvector

FastAPI Backend → Embedding Model → Vector Retrieval → Cross-Encoder → Ollama LLM → Answer


## Evaluation Results

The RAG pipeline was evaluated using a manually curated dataset of 11 questions.

| Metric | Result |
|---|---:|
| Faithfulness | 100% |
| Answer Relevance | 100% |
| Point-level Completeness | 96.67% |
| Fully Complete Answer Rate | 90% |
| Retrieval Recall@5 | 100% |
| Reranking Recall@2 | 100% |

The evaluation covers:
- Whether generated answers are grounded in retrieved context
- Relevance of answers to user questions
- Completeness of answers, including multi-part questions
- Retrieval quality and reranking effectiveness

*Note: Results are based on the current evaluation dataset and are not a guarantee of performance across all documents or queries.*


## Prerequisites

Make sure the following tools are installed:

- Docker
- Docker Compose
- Flutter SDK
- Ollama

### AI Model

Pull the Gemma 3 model used by the application:

```bash
ollama pull gemma3:4b
```

Verify that the model is available:

```bash
ollama list
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/snehas513/ai-research-assistant
cd ai-research-assistant
```

### 2. Configure Environment Variables

Create your local environment file:

```bash
cp .env.example .env
```

Update `.env` with your PostgreSQL database credentials.

Ensure `DATABASE_URL` uses the Docker service hostname `postgres`.

### 3. Start Ollama

Make sure Ollama is running on your Mac.

Pull the required model if you haven't already:

```bash
ollama pull gemma3:4b
```

The backend connects to Ollama using:

`http://host.docker.internal:11434/api/generate`

### 4. Start the Backend and Database

From the project root:

```bash
docker compose up --build -d
```

### 5. Run Database Migrations

```bash
docker compose exec backend alembic upgrade head
```

### 6. Verify the Backend

Open:

- API: http://localhost:8000
- Swagger documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health

To view container logs:

```bash
docker compose logs -f backend
```

### 7. Stop the Application

```bash
docker compose down
```

## Running the Flutter Application

### 1. Navigate to the Frontend

```bash
cd frontend
```

### 2. Install Dependencies

```bash
flutter pub get
```

### 3. Run the Application

Start an Android emulator, then run:

```bash
flutter run
```

### Backend Configuration

For Android emulator development, the Flutter application uses:

```dart
const String baseUrl = 'http://10.0.2.2:8000';
```

The address `10.0.2.2` allows the Android emulator to access the backend running on the host machine.


## API Endpoints

The backend exposes the following REST API endpoints:

| Method | Endpoint | Description |
|---|---|---|
| POST | `/documents/upload` | Upload a PDF document |
| GET | `/documents/` | List uploaded documents |
| DELETE | `/documents/{document_id}` | Delete a document |
| POST | `/search/` | Search documents and generate answers |
| GET | `/conversations/` | List conversations |
| POST | `/conversations/` | Create a conversation |
| GET | `/conversations/{conversation_id}` | Retrieve conversation details |
| POST | `/conversations/{conversation_id}/messages` | Send a message in a conversation |
| GET | `/health` | Check backend health |

Interactive API documentation is available through Swagger UI:

`http://localhost:8000/docs`

## Application Screenshots

### Home Screen
![Home Screen](screenshots/home.png)

### Conversation History
![Conversation History](screenshots/conversation_history.png)
