from fastapi import FastAPI, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import base64
from dotenv import load_dotenv
import os

# Load .env from project root (if present)
load_dotenv()
# Also attempt to load backend/.env explicitly so running from project root finds backend secrets
_backend_env = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(_backend_env):
    load_dotenv(_backend_env, override=False)


from services.langchain_service import LangChainAgentService
from services.mongodb_service import MongoDBService

app = FastAPI(title="Aristotle-I API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize MongoDB service
mongodb_service = MongoDBService(
    connection_string=os.getenv("MONGODB_CONNECTION_STRING"),
    database_name=os.getenv("MONGODB_PERFORMANCE_DATABASE"),
    allowed_collections=[
        col for col in [
            os.getenv("MONGODB_COLLECTION_MATRIX"),
            os.getenv("MONGODB_AGENT_PERFORMANCE"),
            os.getenv("MONGODB_REVIEWER_COLLECTION")
        ] if col and col.strip()
    ]
)

# Initialize LangChain Agent with Universal LLM Support
# Supports: OpenAI, Groq, Gemini, Claude, OpenRouter, Local LLMs
agent_service = LangChainAgentService(
    api_key=os.getenv("LLM_API_KEY", ""),
    api_url=os.getenv("LLM_API_URL", "https://api.groq.com/openai/v1/chat/completions"),
    mongodb_service=mongodb_service,
    model_name=os.getenv("LLM_MODEL", "mixtral-8x7b-32768"),
    temperature=float(os.getenv("LLM_TEMPERATURE", "0.7"))
)


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: List[Message] = []
    attachments: Optional[List[Dict[str, str]]] = None


class ChatResponse(BaseModel):
    message: str
    metadata: Optional[Dict[str, Any]] = None


@app.get("/")
async def root():
    return {
        "app": "Aristotle-I API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/health")
async def health_check():
    mongo_status = mongodb_service.check_connection()
    return {
        "status": "healthy",
        "mongodb": "connected" if mongo_status else "disconnected",
        "llm": "configured"
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        conversation_history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.history
        ]

        message_with_context = request.message
        if request.attachments:
            attachment_info = "\n\n" + "\n".join([
                f"[User attached {att.get('type', 'file')}: {att.get('name', 'unknown')}]"
                for att in request.attachments
            ])
            message_with_context += attachment_info

        # Use LangChain agent with conversation memory
        # Generate conversation ID from history length to maintain separate threads
        conversation_id = request.history[0].content[:20] if request.history else "default"

        response = await agent_service.chat(
            message=message_with_context,
            conversation_id=conversation_id,
            history=conversation_history
        )

        return ChatResponse(
            message=response["message"],
            metadata=response.get("metadata")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# File upload endpoint: attempt to import File/UploadFile. If multipart support is missing,
# register a fallback endpoint that returns an explanatory error to avoid import-time failures.
try:
    from fastapi import File, UploadFile

    @app.post("/api/upload")
    async def upload_file(file: UploadFile = File(...)):
        try:
            contents = await file.read()

            file_type = "file"
            if file.content_type and file.content_type.startswith("image/"):
                file_type = "image"
            elif file.content_type and file.content_type.startswith("audio/"):
                file_type = "audio"

            encoded_content = base64.b64encode(contents).decode('utf-8')

            return {
                "filename": file.filename,
                "content_type": file.content_type,
                "type": file_type,
                "size": len(contents),
                "data": encoded_content[:100] + "..."
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

except Exception:
    @app.post("/api/upload")
    async def upload_file_unavailable():
        # Multipart support isn't available in this environment; inform the caller.
        raise HTTPException(status_code=501, detail="File upload endpoint unavailable because python-multipart is not installed")


@app.post("/api/clear")
async def clear_conversation():
    return {"status": "success", "message": "Conversation cleared"}


@app.get("/api/collections")
async def get_collections():
    try:
        collections = mongodb_service.get_allowed_collections()
        return {"collections": collections}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/schema/{collection_name}")
async def get_collection_schema(collection_name: str):
    try:
        schema = mongodb_service.get_collection_schema(collection_name)
        return {"collection": collection_name, "schema": schema}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
