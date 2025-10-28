"""
LangChain + LangGraph Agent Service with Universal LLM Support

This service creates an intelligent agent using:
- LangGraph for agent workflow and state management
- Universal LLM support (OpenAI, Groq, Gemini, Claude, OpenRouter, Local LLMs)
- Conversation memory using LangGraph's built-in checkpointing
- MongoDB query tools for database interaction
"""

from typing import Any, Dict, List, Optional, Annotated, TypedDict, Sequence
import json
import os
from operator import add

from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode


class AgentState(TypedDict):
    """State for the conversational agent"""
    messages: Annotated[Sequence[BaseMessage], add]
    mongodb_context: Optional[str]


class LangChainAgentService:
    """
    Universal conversational agent using LangGraph with:
    - Conversation memory (remembers full conversation history)
    - MongoDB query tools
    - Universal LLM support (any provider)
    """

    def __init__(self, api_key: str, api_url: str, mongodb_service, model_name: str, temperature: float = 0.7):
        """
        Initialize the LangGraph agent with universal LLM support

        Args:
            api_key: LLM API key (works with any provider)
            api_url: LLM API endpoint URL
            mongodb_service: MongoDB service instance
            model_name: Model to use (provider-specific)
            temperature: Sampling temperature (0.0-1.0)

        Supported Providers:
            - OpenAI: https://api.openai.com/v1/chat/completions (gpt-4, gpt-3.5-turbo)
            - Groq: https://api.groq.com/openai/v1/chat/completions (mixtral-8x7b-32768, llama3-70b)
            - Google Gemini: https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent
            - Anthropic Claude: https://api.anthropic.com/v1/messages (claude-3-5-sonnet)
            - OpenRouter: https://openrouter.ai/api/v1/chat/completions (100+ models)
            - Local LLMs: http://localhost:11434/api/chat (Ollama, LM Studio)
        """
        self.mongodb_service = mongodb_service
        self.model_name = model_name
        self.api_url = api_url
        self.api_key = api_key
        self.temperature = temperature

        # Detect provider from URL
        self.provider = self._detect_provider(api_url)

        # Initialize LLM based on provider
        if self.provider == "gemini":
            # Gemini requires special handling - use custom API wrapper
            from .universal_llm_service import UniversalLLMService
            self.llm = self._create_gemini_wrapper(api_key, api_url, model_name, temperature)
        elif self.provider == "anthropic":
            # Anthropic Claude
            try:
                from langchain_anthropic import ChatAnthropic
                self.llm = ChatAnthropic(
                    anthropic_api_key=api_key,
                    model_name=model_name,
                    temperature=temperature,
                    max_tokens=2048
                )
            except ImportError:
                # Fallback to OpenAI-compatible wrapper
                self.llm = self._create_openai_compatible_llm(api_key, api_url, model_name, temperature)
        else:
            # OpenAI-compatible (OpenAI, Groq, OpenRouter, Local LLMs)
            self.llm = self._create_openai_compatible_llm(api_key, api_url, model_name, temperature)

        # Create tools for MongoDB interaction
        self.tools = self._create_tools()

        # Bind tools to LLM
        self.llm_with_tools = self.llm.bind_tools(self.tools)

        # Initialize memory saver for conversation persistence
        self.memory = MemorySaver()

        # Build the agent graph
        self.agent_graph = self._build_agent_graph()

    def _detect_provider(self, url: str) -> str:
        """Detect LLM provider from API URL"""
        url_lower = url.lower()

        if "generativelanguage.googleapis.com" in url_lower:
            return "gemini"
        elif "anthropic.com" in url_lower:
            return "anthropic"
        elif "groq.com" in url_lower:
            return "groq"
        elif "openrouter.ai" in url_lower:
            return "openrouter"
        elif "openai.com" in url_lower:
            return "openai"
        elif "localhost" in url_lower or "127.0.0.1" in url_lower:
            return "local"
        else:
            return "openai-compatible"

    def _create_openai_compatible_llm(self, api_key: str, api_url: str, model: str, temperature: float):
        """Create OpenAI-compatible LLM (works with OpenAI, Groq, OpenRouter, Local LLMs)"""
        return ChatOpenAI(
            openai_api_key=api_key,
            openai_api_base=api_url.replace("/chat/completions", ""),  # Remove endpoint path
            model_name=model,
            temperature=temperature,
            max_tokens=2048
        )

    def _create_gemini_wrapper(self, api_key: str, api_url: str, model: str, temperature: float):
        """Create Gemini-compatible wrapper"""
        # Note: For full Gemini support, install langchain-google-genai
        # For now, use OpenAI-compatible wrapper with special URL
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                google_api_key=api_key,
                model=model,
                temperature=temperature
            )
        except ImportError:
            # Fallback: Use OpenAI wrapper with custom URL
            return self._create_openai_compatible_llm(api_key, api_url, model, temperature)

    def _create_tools(self) -> List:
        """Create LangChain tools for MongoDB operations"""

        @tool
        def query_mongodb_collection(collection_name: str, filter_query: Optional[str] = None, limit: int = 10) -> str:
            """
            Query a MongoDB collection with optional filters.

            Args:
                collection_name: Name of the collection to query
                filter_query: JSON string of filter query (e.g., '{"status": "active"}')
                limit: Maximum number of documents to return (default: 10)

            Returns:
                JSON string of query results
            """
            try:
                # Parse filter query if provided
                filter_dict = json.loads(filter_query) if filter_query else {}

                # Query MongoDB
                results = self.mongodb_service.query_collection(
                    collection_name=collection_name,
                    filter_query=filter_dict,
                    limit=limit
                )

                return json.dumps({
                    "success": True,
                    "collection": collection_name,
                    "count": len(results),
                    "data": results
                }, default=str, indent=2)

            except Exception as e:
                return json.dumps({
                    "success": False,
                    "error": str(e)
                })

        @tool
        def get_available_collections() -> str:
            """
            Get list of available MongoDB collections.

            Returns:
                JSON string with available collections and their schemas
            """
            try:
                collections_info = self.mongodb_service.get_collections_info()
                collections_list = self.mongodb_service.get_allowed_collections()

                return json.dumps({
                    "success": True,
                    "collections": collections_list,
                    "schemas": collections_info
                }, default=str, indent=2)

            except Exception as e:
                return json.dumps({
                    "success": False,
                    "error": str(e)
                })

        @tool
        def count_documents_in_collection(collection_name: str, filter_query: Optional[str] = None) -> str:
            """
            Count documents in a MongoDB collection with optional filters.

            Args:
                collection_name: Name of the collection
                filter_query: JSON string of filter query (optional)

            Returns:
                JSON string with document count
            """
            try:
                filter_dict = json.loads(filter_query) if filter_query else {}
                count = self.mongodb_service.count_documents(
                    collection_name=collection_name,
                    filter_query=filter_dict
                )

                return json.dumps({
                    "success": True,
                    "collection": collection_name,
                    "count": count
                })

            except Exception as e:
                return json.dumps({
                    "success": False,
                    "error": str(e)
                })

        return [query_mongodb_collection, get_available_collections, count_documents_in_collection]

    def _build_agent_graph(self) -> StateGraph:
        """Build the LangGraph agent workflow with memory"""

        # Create the graph
        workflow = StateGraph(AgentState)

        # Define agent node
        def agent_node(state: AgentState):
            """Agent decision-making node"""
            messages = state["messages"]

            # Create system prompt
            system_prompt = self._create_system_prompt()

            # Prepend system message if not already present
            if not messages or not isinstance(messages[0], SystemMessage):
                messages = [SystemMessage(content=system_prompt)] + list(messages)

            # Call LLM with tools
            response = self.llm_with_tools.invoke(messages)

            return {"messages": [response]}

        # Define tool node
        tool_node = ToolNode(self.tools)

        # Add nodes to graph
        workflow.add_node("agent", agent_node)
        workflow.add_node("tools", tool_node)

        # Set entry point
        workflow.set_entry_point("agent")

        # Define conditional edges
        def should_continue(state: AgentState):
            """Determine if agent should continue or end"""
            messages = state["messages"]
            last_message = messages[-1]

            # If there are tool calls, continue to tools
            if hasattr(last_message, "tool_calls") and last_message.tool_calls:
                return "tools"

            # Otherwise, end
            return END

        workflow.add_conditional_edges(
            "agent",
            should_continue,
            {
                "tools": "tools",
                END: END
            }
        )

        # Add edge from tools back to agent
        workflow.add_edge("tools", "agent")

        # Compile graph with memory
        return workflow.compile(checkpointer=self.memory)

    def _create_system_prompt(self) -> str:
        """Create the system prompt for the agent"""
        collections_info = self.mongodb_service.get_collections_info()

        system_prompt = """You are Aristotle-I, an intelligent conversational AI assistant with access to a MongoDB database.

Your capabilities:
1. **Natural Conversation**: Engage in friendly, helpful conversations while remembering previous messages
2. **Database Queries**: Query MongoDB collections using the available tools when users ask for data
3. **Data Analysis**: Provide insights and analysis based on database information
4. **Context Awareness**: Remember the entire conversation history and refer back to previous topics

Available MongoDB Collections:
"""

        for coll_name, schema in collections_info.items():
            system_prompt += f"\n- **{coll_name}**:\n"
            if schema:
                fields = list(schema.keys())[:10]
                system_prompt += f"  Sample fields: {', '.join(fields)}\n"

        system_prompt += """

Tools Available:
- query_mongodb_collection: Query any collection with filters
- get_available_collections: Get list of all collections and schemas
- count_documents_in_collection: Count documents matching criteria

Guidelines:
1. **Use tools proactively**: When users ask about data, use the tools to query MongoDB
2. **Remember context**: Reference previous messages in the conversation naturally
3. **Be conversational**: Engage naturally while being informative
4. **Explain your reasoning**: Tell users what you're doing and why
5. **Handle errors gracefully**: If a query fails, suggest alternatives

Important:
- Always acknowledge previous messages when relevant
- Use tools to fetch real data rather than making assumptions
- Provide clear, actionable insights from data
- Ask clarifying questions when needed"""

        return system_prompt

    async def chat(
        self,
        message: str,
        conversation_id: str = "default",
        history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Process a chat message with full conversation memory

        Args:
            message: User's message
            conversation_id: Unique conversation ID for memory persistence
            history: Optional message history (will be added to memory)

        Returns:
            Dict with response message and metadata
        """
        try:
            # Create thread config for memory
            config = {"configurable": {"thread_id": conversation_id}}

            # Prepare initial state
            messages = []

            # Add history if provided and memory is empty
            if history:
                for msg in history:
                    if msg["role"] == "user":
                        messages.append(HumanMessage(content=msg["content"]))
                    elif msg["role"] == "assistant":
                        messages.append(AIMessage(content=msg["content"]))

            # Add current message
            messages.append(HumanMessage(content=message))

            initial_state = {
                "messages": messages
            }

            # Run the agent
            result = await self.agent_graph.ainvoke(initial_state, config)

            # Extract final response
            final_messages = result["messages"]
            assistant_message = final_messages[-1]

            # Get response content
            response_content = assistant_message.content if hasattr(assistant_message, "content") else str(assistant_message)

            # Prepare metadata
            metadata = {
                "model": self.model_name,
                "conversation_id": conversation_id,
                "tools_used": self._extract_tools_used(result["messages"]),
                "message_count": len(result["messages"])
            }

            return {
                "message": response_content,
                "metadata": metadata
            }

        except Exception as e:
            return {
                "message": f"I apologize, but I encountered an error: {str(e)}. Please try rephrasing your question.",
                "metadata": {
                    "error": str(e),
                    "model": self.model_name
                }
            }

    def _extract_tools_used(self, messages: List[BaseMessage]) -> List[str]:
        """Extract list of tools used in the conversation"""
        tools_used = []
        for msg in messages:
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                for tool_call in msg.tool_calls:
                    if "name" in tool_call:
                        tools_used.append(tool_call["name"])
        return list(set(tools_used))

    def clear_memory(self, conversation_id: str = "default"):
        """Clear conversation memory for a specific thread"""
        # Note: MemorySaver doesn't have a direct clear method
        # In production, you'd implement this with a database-backed checkpointer
        pass


