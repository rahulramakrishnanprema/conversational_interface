import httpx
import json
from typing import List, Dict, Any, Optional

from .langchain_service import LangchainLikeService


class LLMService:
    def __init__(self, api_key: str, model_name: str, api_url: str | None = None):
        """Initialize LLMService.

        api_url: optional endpoint URL to call for chat completions. If not provided,
        falls back to OpenRouter default used previously.
        """
        self.api_key = api_key
        self.model_name = model_name
        # allow overriding the base URL (e.g., groq api url)
        self.base_url = api_url or "https://openrouter.ai/api/v1/chat/completions"

    def _create_system_prompt(self, mongodb_service) -> str:
        collections_info = mongodb_service.get_collections_info()

        system_prompt = """You are Aristotle-I, an intelligent conversational AI assistant with access to a MongoDB database.

Your capabilities:
1. Answer questions about data in the MongoDB database
2. Query specific collections when users ask for information
3. Provide insights and analysis based on available data
4. Explain database structure and available information

Available MongoDB Collections:
"""

        for coll_name, schema in collections_info.items():
            system_prompt += f"\n- {coll_name}:\n"
            if schema:
                system_prompt += f"  Sample fields: {', '.join(list(schema.keys())[:10])}\n"

        system_prompt += """

When users ask about data:
1. Identify which collection(s) might contain the relevant information
2. If you need to query the database, request it in this format:
   [QUERY_REQUEST: collection_name, filter_json, limit]
3. Provide clear, helpful responses based on the data

Important guidelines:
- Be conversational and helpful
- If you're unsure about data, ask for clarification
- Explain your reasoning when providing insights
- If data is not available, suggest alternatives

Always be professional, accurate, and user-friendly."""

        return system_prompt

    async def chat(
        self,
        message: str,
        history: List[Dict[str, str]],
        mongodb_service
    ) -> Dict[str, Any]:
        try:
            system_prompt = self._create_system_prompt(mongodb_service)

            # prepare a lightweight LangChain-like adapter (for future integration)
            lc = LangchainLikeService(mongodb_service)

            # allow the user or system to include an explicit query request inside the message
            # format: [QUERY_REQUEST: collection_name, {"field": "value"}, limit]
            query_info = self._extract_bracket_query(message, mongodb_service)
            if query_info is None and self._should_query_database(message):
                query_info = self._extract_query_intent(message, mongodb_service)

            if query_info:
                # fetch data via the adapter
                query_result = lc.retrieve(
                    collection_name=query_info["collection"],
                    filter_query=query_info.get("filter", {}),
                    limit=query_info.get("limit", 10)
                )

                data_context = f"\n\nDatabase Query Results:\n{json.dumps(query_result, indent=2, default=str)}"
                message = message + data_context

            messages = [
                {"role": "system", "content": system_prompt},
                *history,
                {"role": "user", "content": message}
            ]

            async with httpx.AsyncClient(timeout=60.0) as client:
                # Guard: ensure API key is present
                if not self.api_key or self.api_key.strip() == "":
                    return {
                        "message": "LLM API key is missing. Please set a valid LLM_API_KEY in your environment.",
                        "metadata": {"model": self.model_name, "query_used": bool(query_info)}
                    }

                # If base_url contains a {model} placeholder, substitute the configured model name
                request_url = self.base_url
                try:
                    if "{model}" in request_url:
                        request_url = request_url.format(model=self.model_name)
                except Exception:
                    request_url = self.base_url

                # If the user configured any generativelanguage host, prepare a set of known Google endpoint candidates
                endpoint_candidates = None
                if "generativelanguage.googleapis.com" in request_url:
                    endpoint_candidates = [
                        f"https://generativelanguage.googleapis.com/v1/models/{self.model_name}:generateMessage",
                        f"https://generativelanguage.googleapis.com/v1beta2/models/{self.model_name}:generateMessage",
                        f"https://generativelanguage.googleapis.com/v1/models/{self.model_name}:generateText",
                        f"https://generativelanguage.googleapis.com/v1beta2/models/{self.model_name}:generateText",
                        f"https://generativelanguage.googleapis.com/v1/models/{self.model_name}:generate",
                        f"https://generativelanguage.googleapis.com/v1beta2/models/{self.model_name}:generate",
                        f"https://generativelanguage.googleapis.com/v1/models/{self.model_name}:generateContent",
                        f"https://generativelanguage.googleapis.com/v1beta2/models/{self.model_name}:generateContent",
                    ]

                # If the URL looks like Google's generativelanguage API, it typically expects an API key query param (or OAuth). We will
                # attempt to send the key as a query param instead of Authorization header when the URL contains 'generativelanguage.googleapis.com'.
                is_google_glm = endpoint_candidates is not None

                headers = {"Content-Type": "application/json"}
                params = None
                if not is_google_glm:
                    headers["Authorization"] = f"Bearer {self.api_key}"
                else:
                    # we'll pass the API key as a query param; many Google APIs accept ?key=API_KEY
                    params = {"key": self.api_key}

                # Build request body adapted for Google GLM vs OpenRouter/OpenAI style
                if is_google_glm:
                    response = None
                    last_err = None
                    # iterate endpoint candidates and a set of payload shapes per endpoint until one succeeds
                    for ep in endpoint_candidates:
                        # Build payload variants for each endpoint type
                        bodies = []
                        if ":generateMessage" in ep or ":generateContent" in ep:
                            # message-based payloads
                            bodies.extend([
                                {"messages": [{"author": "user", "content": [{"type": "text", "text": message}]}]},
                                {"message": {"author": "user", "content": [{"type": "text", "text": message}]}},
                                {"model": self.model_name, "messages": [{"author": "user", "content": [{"type": "text", "text": message}]}]},
                                {"model": self.model_name, "message": {"author": "user", "content": [{"type": "text", "text": message}]}}
                            ])
                        if ":generateText" in ep or ":generate" in ep:
                            bodies.extend([
                                {"prompt": message},
                                {"text": message},
                                {"input": message},
                                {"model": self.model_name, "prompt": message}
                            ])

                        if not bodies:
                            bodies = [{"input": message}]

                        for body in bodies:
                            try:
                                resp = await client.post(ep, headers=headers, params=params, json=body)
                            except Exception as exc:
                                last_err = (500, str(exc))
                                continue
                            if resp.status_code == 200:
                                response = resp
                                request_url = ep
                                break
                            else:
                                try:
                                    errj = resp.json()
                                except Exception:
                                    errj = resp.text
                                last_err = (resp.status_code, errj)
                        if response is not None:
                            break

                    if response is None:
                        # synthesize shim response for downstream handling
                        class _ErrShim:
                            def __init__(self, status, err):
                                self._status = status
                                self._err = err
                            @property
                            def status_code(self):
                                return self._status
                            def json(self):
                                return self._err
                            @property
                            def text(self):
                                return json.dumps(self._err) if not isinstance(self._err, str) else self._err

                        if last_err is None:
                            response = _ErrShim(500, "No response from provider")
                        else:
                            response = _ErrShim(last_err[0], last_err[1])
                else:
                    request_body = {
                        "model": self.model_name,
                        "messages": messages
                    }

                    response = await client.post(
                        request_url,
                        headers=headers,
                        params=params,
                        json=request_body
                    )

                # Better error handling: return friendly messages for auth errors or provider failures
                if response.status_code != 200:
                    # try to capture both structured JSON and plain text for diagnostics
                    try:
                        err_json = response.json()
                    except Exception:
                        err_json = None

                    resp_text = None
                    try:
                        resp_text = response.text
                    except Exception:
                        resp_text = None

                    # detect authentication errors
                    auth_error = False
                    if response.status_code in (401, 403):
                        auth_error = True
                    elif isinstance(err_json, dict):
                        e = err_json.get("error")
                        if isinstance(e, dict) and e.get("code") in ("invalid_api_key", "invalid_request_error"):
                            auth_error = True
                        if isinstance(e, str) and "invalid api key" in e.lower():
                            auth_error = True

                    if auth_error:
                        return {
                            "message": "LLM authentication failed: the configured LLM API key appears invalid. Please verify your LLM_API_KEY in the backend environment and restart the server.",
                            "metadata": {"model": self.model_name, "status_code": response.status_code, "provider_error": err_json, "provider_text": resp_text}
                        }

                    # Specific guidance for 404s and 400s from Google GLM
                    if is_google_glm and response.status_code == 404:
                        return {
                            "message": "LLM provider returned 404: model or endpoint not found. Verify LLM_MODEL is correct and the model is accessible in your Google project (and that the endpoint path is correct).",
                            "metadata": {"model": self.model_name, "status_code": response.status_code, "provider_error": err_json, "provider_text": resp_text}
                        }

                    if is_google_glm and response.status_code == 400:
                        return {
                            "message": "LLM provider (Google Generative API) returned 400 — request body or model may be invalid. Check that the requested model name is valid and the API key has access.",
                            "metadata": {"model": self.model_name, "status_code": response.status_code, "provider_error": err_json, "provider_text": resp_text}
                        }

                    # For Google GLM, include provider details to help debugging when field mismatch occurs
                    if is_google_glm:
                        return {
                            "message": "LLM provider (Google Generative API) returned an error — see metadata.provider_error / provider_text for details.",
                            "metadata": {"model": self.model_name, "status_code": response.status_code, "provider_error": err_json, "provider_text": resp_text}
                        }

                    # other provider errors - return a generic, non-leaky message and include status in metadata
                    return {
                        "message": "LLM provider returned an error while processing the request. Please try again later.",
                        "metadata": {"model": self.model_name, "status_code": response.status_code, "provider_error": err_json, "provider_text": resp_text}
                    }

                # Parse the response robustly across providers
                try:
                    result = response.json()
                except Exception:
                    result = {"raw_text": response.text}

                assistant_message = None
                # Try common patterns
                if isinstance(result, dict):
                    # OpenRouter/OpenAI style
                    if "choices" in result and isinstance(result["choices"], list) and result["choices"]:
                        c = result["choices"][0]
                        if isinstance(c.get("message"), dict):
                            assistant_message = c["message"].get("content")
                        else:
                            assistant_message = c.get("text") or c.get("content")

                    # Google GLM-style: responses or candidates
                    if assistant_message is None and "responses" in result and isinstance(result["responses"], list) and result["responses"]:
                        # responses -> content -> text
                        r = result["responses"][0]
                        # try different shapes
                        if "content" in r and isinstance(r["content"], list) and r["content"]:
                            # content items may have 'text'
                            texts = []
                            for item in r["content"]:
                                if isinstance(item, dict) and "text" in item:
                                    texts.append(item["text"])
                            assistant_message = "\n".join(texts) if texts else None

                    if assistant_message is None and "candidates" in result and isinstance(result["candidates"], list) and result["candidates"]:
                        cand = result["candidates"][0]
                        if isinstance(cand, dict):
                            assistant_message = cand.get("content") or cand.get("text")

                if assistant_message is None:
                    # Fallback to stringifying the result (safe) so user gets feedback
                    assistant_message = json.dumps(result) if not isinstance(result, str) else result

                return {
                    "message": assistant_message,
                    "metadata": {
                        "model": self.model_name,
                        "query_used": bool(query_info),
                        "provider_raw": (result if isinstance(result, dict) else None)
                    }
                }

        except Exception as e:
            return {
                "message": f"I apologize, but I encountered an error: {str(e)}. Please try again.",
                "metadata": {"error": str(e)}
            }

    def _should_query_database(self, message: str) -> bool:
        query_keywords = [
            "show", "get", "find", "list", "how many", "count",
            "what are", "tell me about", "data", "records",
            "information", "search", "lookup"
        ]
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in query_keywords)

    def _extract_bracket_query(self, message: str, mongodb_service) -> Optional[Dict[str, Any]]:
        """Parse explicit [QUERY_REQUEST: ...] instructions in the message."""
        start = message.find("[QUERY_REQUEST:")
        if start == -1:
            return None

        end = message.find("]", start)
        if end == -1:
            return None

        content = message[start + len("[QUERY_REQUEST:"):end].strip()
        # expected: collection_name, filter_json, limit
        parts = [p.strip() for p in content.split(",", 2)]

        if not parts:
            return None

        collection = parts[0]
        filter_obj = {}
        limit = 10

        if len(parts) >= 2 and parts[1]:
            try:
                filter_obj = json.loads(parts[1])
            except Exception:
                filter_obj = {}

        if len(parts) == 3 and parts[2]:
            try:
                limit = int(parts[2])
            except Exception:
                limit = 10

        # validate collection
        allowed = mongodb_service.get_allowed_collections()
        if collection not in allowed:
            return None

        return {"collection": collection, "filter": filter_obj, "limit": limit}

    def _extract_query_intent(
        self,
        message: str,
        mongodb_service
    ) -> Optional[Dict[str, Any]]:
        collections = mongodb_service.get_allowed_collections()
        message_lower = message.lower()

        for collection in collections:
            if collection.lower() in message_lower:
                return {
                    "collection": collection,
                    "filter": {},
                    "limit": 10
                }

        if collections:
            return {
                "collection": collections[0],
                "filter": {},
                "limit": 10
            }

        return None
