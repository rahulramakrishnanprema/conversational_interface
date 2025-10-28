# Aristotle-I - Intelligent Conversational AI Agent

**A production-ready conversational AI featuring LangChain + LangGraph + Groq for intelligent conversations with memory**

## 🚀 Quick Start

### 1. Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Start Backend Server
```bash
python main.py
```
Backend runs on: http://localhost:8000

### 3. Start Frontend (New Terminal)
```bash
npm install
npm run dev
```
Frontend runs on: http://localhost:5173

---

## ✨ Features

### 🧠 Advanced AI Agent
- **Conversation Memory**: Remembers entire chat history automatically
- **LangGraph Workflow**: Intelligent reasoning and decision-making
- **Tool Usage**: Automatically queries MongoDB when needed
- **Context Awareness**: References previous messages naturally

### ⚡ High Performance
- **Groq LLM**: 500+ tokens/second (10x faster than GPT-4)
- **Cost Effective**: Much cheaper than OpenAI
- **Multiple Models**: Choose from several optimized models

### 🗄️ MongoDB Integration
- **Automated Queries**: Agent decides when to query database
- **Schema Aware**: Understands collection structure
- **Tool-Based**: Uses LangChain tools for data access

### 🎨 Modern UI
- Beautiful React interface
- Real-time chat
- Message history
- Responsive design

---

## 📚 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Detailed setup guide
- **[REFACTOR_SUMMARY.md](REFACTOR_SUMMARY.md)** - Complete refactor details  
- **[backend/AGENT_README.md](backend/AGENT_README.md)** - Agent architecture

---

## 🎯 What Makes This Special?

### Before (Basic LLM):
```
User → API → LLM → Response
No memory | No tools | No intelligence
```

### After (Intelligent Agent):
```
User → LangGraph Agent → Decision Making
         ↓                      ↓
    Conversation          MongoDB Tools
       Memory             ↓
         ↓            Automated Queries
    Full Context            ↓
         ↓              Smart Response
    Intelligent Answer
```

---

## Features

### Frontend (React + TypeScript)
- Modern ChatGPT-like conversational interface
- Aristotle-I branding with custom logo
- Conversation history with sidebar
- Real-time message streaming
- Responsive design for all devices
- Copy message functionality
- New chat creation
- Beautiful UI with Tailwind CSS

### Backend (Python + FastAPI)
- OpenRouter LLM integration (free tier available)
- MongoDB read-only data access
- Intelligent query detection
- Schema-aware responses
- RESTful API with CORS
- Environment-based configuration

## Project Structure

```
aristotle-i/
├── src/                    # React frontend
│   ├── components/         # UI components
│   ├── services/          # API services
│   ├── hooks/             # Custom React hooks
│   └── types/             # TypeScript types
├── backend/               # Python backend
│   ├── services/          # LLM and MongoDB services
│   ├── main.py           # FastAPI application
│   └── requirements.txt   # Python dependencies
└── public/               # Static assets
```

## Setup Instructions

### Prerequisites
- Node.js 18+ and npm
- Python 3.9+
- MongoDB instance (local or cloud)
- OpenRouter API key (free tier available)

### Frontend Setup

1. Install dependencies:
```bash
npm install
```

2. Create `.env` file:
```bash
cp .env.example .env
```

3. Configure the API URL in `.env`:
```env
VITE_API_URL=http://localhost:8000
```

4. Start the development server:
```bash
npm run dev
```

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file:
```bash
cp .env.example .env
```

4. Configure environment variables:
```env
OPENROUTER_API_KEY=your_openrouter_api_key
MONGODB_URI=your_mongodb_connection_string
MONGODB_DATABASE=your_database_name
ALLOWED_COLLECTIONS=users,products,orders
MODEL_NAME=meta-llama/llama-3.1-8b-instruct:free
```

5. Start the backend server:
```bash
python main.py
```

Or with uvicorn:
```bash
uvicorn main:app --reload
```

## Getting API Keys

### OpenRouter API Key
1. Visit [OpenRouter.ai](https://openrouter.ai/)
2. Sign up for a free account
3. Navigate to API Keys section
4. Generate a new API key
5. Add it to `backend/.env`

### MongoDB
- Use MongoDB Atlas (free tier available)
- Or use a local MongoDB instance
- Get your connection string and add to `backend/.env`

## Features in Detail

### Conversational Interface
- Natural language queries to your database
- Context-aware responses
- Conversation history management
- Multi-turn conversations

### Database Integration
- Read-only access to MongoDB
- Configurable collection whitelist
- Automatic schema detection
- Intelligent query generation

### Security
- No write operations to database
- Collection-level access control
- API key protection
- CORS configuration

## Usage Examples

Ask Aristotle-I questions like:
- "Show me all users in the database"
- "How many products do we have?"
- "Find orders from last week"
- "What information is available about customers?"
- "Give me insights about the data"

## API Endpoints

### Backend API
- `GET /api/health` - Health check
- `POST /api/chat` - Send message
- `GET /api/collections` - Get allowed collections
- `GET /api/schema/{collection}` - Get collection schema
- `POST /api/clear` - Clear conversation

## Production Build

Build the frontend for production:
```bash
npm run build
```

The built files will be in the `dist/` directory.

## Technologies Used

### Frontend
- React 18
- TypeScript
- Vite
- Tailwind CSS
- Lucide React (icons)

### Backend
- FastAPI
- Python 3.9+
- PyMongo
- HTTPX
- OpenRouter API

## License

MIT

## Support

For issues or questions, please open an issue in the repository.
