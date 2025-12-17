# Physical AI Chatbot API

RAG-based chatbot backend for the Physical AI & Humanoid Robotics textbook.

## Architecture

- Framework: FastAPI with uv package manager
- LLM: Google Gemini 1.5 Flash (free tier)
- Embeddings: Qdrant FastEmbed - BAAI/bge-small-en-v1.5 (384-dim, local, free)
- Vector DB: Qdrant Cloud (free tier)
- Cost: $0 (all free services)

## Setup
1. Install dependencies (in separate terminal)

```bash
cd api
export PATH="$HOME/.local/bin:$PATH"

# Install dependencies
uv add fastapi uvicorn fastembed agents qdrant-client pydantic pydantic-settings python-dotenv httpx tiktoken sse-starlette

# Install dev dependencies
uv add --dev pytest pytest-asyncio httpx
```

2. Test Qdrant connection

```bash
uv run python scripts/test_qdrant.py
```

3. Index textbook content

```bash
uv run python scripts/index_content.py
```

4. Start API server

```bash
uv run uvicorn src.main:app --reload --port 8000
```

## API Endpoints

- `GET /api/health` - Health check
- `POST /api/chat` - Chat with streaming (SSE)
- `POST /api/chat/sync` - Chat without streaming

## Features Implemented

✅ All backend Phase 0-3 complete!

See full documentation in chatbot_setup.md for usage details.

## API Endpoints

### Health Check

`GET /api/health`

Returns application health status.

Example response:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### Chat (Streaming)

`POST /api/chat`

Chat endpoint with streaming responses using Server-Sent Events (SSE).

Request body:
```json
{
  "message": "What is embodied intelligence?",
  "selected_text": null,
  "current_page": null,
  "conversation_history": []
}
```

Response: Server-Sent Events stream with multiple event types:
- `sources`: Contains citation information
- `content`: Contains response chunks
- `done`: Indicates completion

### Chat (Synchronous)

`POST /api/chat/sync`

Synchronous chat endpoint without streaming.

Request body:
```json
{
  "message": "What is embodied intelligence?",
  "selected_text": null,
  "current_page": null,
  "conversation_history": []
}
```

Response:
```json
{
  "content": "Response text...",
  "sources": [
    {
      "chapter": 1,
      "lesson": 1,
      "section": "Introduction to Embodied Intelligence",
      "url": "/docs/chapter-01-foundations/lesson-01-intro-embodied-intelligence"
    }
  ]
}
```

## Interactive API Documentation

- Swagger UI: `/docs`
- ReDoc: `/redoc`

## Environment Variables

Required secrets:

- `GEMINI_API_KEY` - Get from https://aistudio.google.com/app/apikey
- `QDRANT_URL` - Qdrant Cloud cluster URL
- `QDRANT_API_KEY` - Qdrant Cloud API key
- `CORS_ORIGINS` - Allowed CORS origins (e.g., `http://localhost:3000,https://muhammed-riaz.github.io`)

## Frontend Integration

This API is designed to work with the Physical AI textbook frontend deployed on GitHub Pages:

- Frontend: https://muhammed-riaz.github.io/physical-ai-humanoid-robotics-textbook/
- Repository: [Your GitHub repo]

### Frontend API Configuration

For production frontend integration, make sure your frontend makes requests to the correct API endpoint:

Base URL: `https://[your-backend-domain]/api` (replace with your actual backend hosting URL)

### CORS Configuration

The backend is configured to accept requests from:
- `http://localhost:3000` (local development)
- `https://muhammed-riaz.github.io` (GitHub Pages deployment)

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export GEMINI_API_KEY=your_key
export QDRANT_URL=your_qdrant_url
export QDRANT_API_KEY=your_qdrant_key

# Run server
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

## Deployment

### Backend Deployment Options

1. **Render** (Recommended for free tier)
2. **Railway**
3. **Hugging Face Spaces** (with Docker)
4. **Fly.io**

### Production Deployment

When deploying to production:

1. Set environment variables with real values
2. Ensure Qdrant collection is populated with textbook content
3. Update CORS origins to include your production domain(s)
4. Monitor the application for proper functionality

## Technology Stack

- Framework: FastAPI
- LLM: Google Gemini 1.5 Flash (free tier)
- Embeddings: Qdrant FastEmbed (BAAI/bge-small-en-v1.5)
- Vector DB: Qdrant Cloud (free tier)
- Streaming: SSE (Server-Sent Events)

## Features

- ✅ Answer questions from textbook content exclusively
- ✅ Text selection queries - Ask about highlighted text
- ✅ Navigation guidance - Get links to relevant lessons
- ✅ Study companion - Recommendations for learning path
- ✅ Streaming responses via Server-Sent Events (SSE)
- ✅ Source citations - Every answer includes chapter/lesson references

## Cost

💰 Total Cost: $0/month

- Gemini API: Free tier (15 requests/minute)
- Qdrant FastEmbed: Local, free
- Qdrant Cloud: Free tier (1GB storage)

## License

MIT License

## Support
For issues and questions, please visit the GitHub repository.