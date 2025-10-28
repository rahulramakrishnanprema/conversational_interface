"""
Test script for LangChain Agent Service
Run this to verify the agent is working correctly
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from services.langchain_service import LangChainAgentService
from services.mongodb_service import MongoDBService


async def test_agent():
    """Test the LangChain agent with various queries"""

    print("🚀 Testing LangChain Agent Service\n")
    print("=" * 60)

    # Initialize MongoDB service (can be None for testing without DB)
    mongodb_service = MongoDBService(
        connection_string=os.getenv("MONGODB_CONNECTION_STRING"),
        database_name=os.getenv("MONGODB_PERFORMANCE_DATABASE", "test_db"),
        allowed_collections=[]
    )

    # Initialize agent with Groq
    groq_api_key = os.getenv("GROQ_API_KEY", "")

    if not groq_api_key:
        print("❌ ERROR: GROQ_API_KEY not found in environment variables")
        print("Please set GROQ_API_KEY in your .env file")
        return

    print(f"✓ Using Groq API Key: {groq_api_key[:20]}...")
    print(f"✓ Model: {os.getenv('GROQ_MODEL', 'mixtral-8x7b-32768')}\n")

    agent = LangChainAgentService(
        groq_api_key=groq_api_key,
        mongodb_service=mongodb_service,
        model_name=os.getenv("GROQ_MODEL", "mixtral-8x7b-32768")
    )

    # Test conversations
    test_cases = [
        {
            "message": "Hello! What can you help me with?",
            "description": "Simple greeting"
        },
        {
            "message": "What collections are available in the database?",
            "description": "MongoDB query (will use tools)"
        },
        {
            "message": "Can you remember what I asked before?",
            "description": "Testing conversation memory"
        }
    ]

    conversation_history = []

    for i, test in enumerate(test_cases, 1):
        print(f"\n{'=' * 60}")
        print(f"Test {i}: {test['description']}")
        print(f"{'=' * 60}")
        print(f"User: {test['message']}")

        try:
            response = await agent.chat(
                message=test['message'],
                conversation_id="test_session",
                history=conversation_history
            )

            print(f"\nAssistant: {response['message']}")
            print(f"\nMetadata:")
            print(f"  - Model: {response['metadata']['model']}")
            print(f"  - Tools used: {response['metadata'].get('tools_used', [])}")
            print(f"  - Message count: {response['metadata']['message_count']}")

            # Add to history
            conversation_history.append({"role": "user", "content": test['message']})
            conversation_history.append({"role": "assistant", "content": response['message']})

            print("\n✓ Test passed!")

        except Exception as e:
            print(f"\n❌ Test failed: {str(e)}")
            import traceback
            traceback.print_exc()

    print(f"\n{'=' * 60}")
    print("🎉 Testing completed!")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    asyncio.run(test_agent())

