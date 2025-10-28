# Aristotle-I Backend API

A Python FastAPI backend that integrates OpenRouter LLM with MongoDB for intelligent conversational data queries.

## Features

- OpenRouter LLM integration for natural language processing
- MongoDB read-only access with configurable allowed collections
- Intelligent query detection and data retrieval
- RESTful API with CORS support
- Conversation history management

## Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and configure:

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
MONGODB_URI=your_mongodb_connection_string_here
MONGODB_DATABASE=your_database_name
ALLOWED_COLLECTIONS=users,products,orders
MODEL_NAME=meta-llama/llama-3.1-8b-instruct:free
```

### 3. Get OpenRouter API Key

1. Visit [OpenRouter](https://openrouter.ai/)
2. Sign up for a free account
3. Generate an API key
4. Add it to your `.env` file

### 4. MongoDB Setup

- Use your existing MongoDB instance
- Configure the connection string in `.env`
- Specify which collections the AI can access in `ALLOWED_COLLECTIONS`

### 5. Run the Server

```bash
python main.py
```

Or use uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

### Health Check
```
GET /api/health
```

### Chat
```
POST /api/chat
Body: {
  "message": "Show me all users",
  "history": []
}
```

### Get Collections
```
GET /api/collections
```

### Get Collection Schema
```
GET /api/schema/{collection_name}
```

### Clear Conversation
```
POST /api/clear
```

## Security

- Read-only database access
- Whitelist-based collection access
- No write operations allowed
- API key protection

## Models

The default model is `meta-llama/llama-3.1-8b-instruct:free` which is free to use on OpenRouter.

You can change to other models like:
- `openai/gpt-3.5-turbo`
- `anthropic/claude-2`
- `google/palm-2-chat-bison`

Check [OpenRouter Models](https://openrouter.ai/models) for all available options.
