# 🌐 Universal LLM Provider Configuration Guide

## ✅ Your System Now Supports ALL Major LLM Providers!

Your Aristotle-I agent now works with **any LLM provider** - just update the `.env` file!

---

## 🎯 Supported Providers

| Provider | Speed | Cost | Context | Best For |
|----------|-------|------|---------|----------|
| **Groq** | ⚡⚡⚡⚡⚡ | 💰 | 32k | Fast inference |
| **OpenAI** | ⚡⚡⚡ | 💰💰💰 | 128k | Best quality |
| **Gemini** | ⚡⚡⚡⚡ | 💰💰 | 1M | Long context |
| **Claude** | ⚡⚡⚡ | 💰💰💰 | 200k | Reasoning |
| **OpenRouter** | ⚡⚡⚡ | 💰-💰💰💰 | Varies | 100+ models |
| **Ollama** | ⚡⚡ | Free | Varies | Local/Private |

---

## 🔧 Provider Configurations

### 1. Groq (Current - Fast & Free!) ⚡

```env
LLM_API_KEY=gsk_YOUR_GROQ_KEY
LLM_MODEL=mixtral-8x7b-32768
LLM_API_URL=https://api.groq.com/openai/v1/chat/completions
```

**Best Models:**
- `mixtral-8x7b-32768` - Best reasoning (32k context)
- `llama-3.3-70b-versatile` - Newest, most capable
- `llama-3.1-8b-instant` - Fastest (8k context)
- `gemma2-9b-it` - Balanced performance

**Get API Key:** https://console.groq.com/

---

### 2. OpenAI (GPT-4) 🤖

```env
LLM_API_KEY=sk-YOUR_OPENAI_KEY
LLM_MODEL=gpt-4o
LLM_API_URL=https://api.openai.com/v1/chat/completions
```

**Best Models:**
- `gpt-4o` - Most capable, multimodal
- `gpt-4-turbo` - Fast GPT-4
- `gpt-3.5-turbo` - Cheaper, still good

**Get API Key:** https://platform.openai.com/api-keys

---

### 3. Google Gemini 🌟

```env
LLM_API_KEY=YOUR_GEMINI_KEY
LLM_MODEL=gemini-1.5-pro
LLM_API_URL=https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent
```

**Best Models:**
- `gemini-1.5-pro` - Best reasoning (1M context!)
- `gemini-1.5-flash` - Fast and efficient
- `gemini-2.0-flash-exp` - Experimental, very fast

**Get API Key:** https://makersuite.google.com/app/apikey

**Note:** Install optional package for better support:
```bash
pip install langchain-google-genai
```

---

### 4. Anthropic Claude 🧠

```env
LLM_API_KEY=sk-ant-YOUR_CLAUDE_KEY
LLM_MODEL=claude-3-5-sonnet-20241022
LLM_API_URL=https://api.anthropic.com/v1/messages
```

**Best Models:**
- `claude-3-5-sonnet-20241022` - Best overall
- `claude-3-opus-20240229` - Most intelligent
- `claude-3-haiku-20240307` - Fastest, cheapest

**Get API Key:** https://console.anthropic.com/

**Note:** Install optional package:
```bash
pip install langchain-anthropic
```

---

### 5. OpenRouter (100+ Models) 🌐

```env
LLM_API_KEY=sk-or-YOUR_OPENROUTER_KEY
LLM_MODEL=anthropic/claude-3.5-sonnet
LLM_API_URL=https://openrouter.ai/api/v1/chat/completions
```

**Popular Models:**
- `anthropic/claude-3.5-sonnet` - Claude via OpenRouter
- `google/gemini-pro-1.5` - Gemini via OpenRouter
- `meta-llama/llama-3.1-70b-instruct` - Open source Llama
- `openai/gpt-4o` - GPT-4 via OpenRouter

**Get API Key:** https://openrouter.ai/keys

**Advantage:** Access 100+ models with one API key!

---

### 6. Local LLMs (Ollama) 🏠

```env
LLM_API_KEY=dummy_key
LLM_MODEL=llama3.1
LLM_API_URL=http://localhost:11434/v1/chat/completions
```

**Setup:**
1. Install Ollama: https://ollama.ai/
2. Pull a model: `ollama pull llama3.1`
3. No API key needed!

**Best Models:**
- `llama3.1` - Most capable open source
- `mistral` - Fast and efficient
- `codellama` - Code-focused

**Advantages:**
- ✅ Completely free
- ✅ No API limits
- ✅ Full privacy
- ✅ Offline capable

---

### 7. LM Studio (Local) 💻

```env
LLM_API_KEY=dummy_key
LLM_MODEL=local-model
LLM_API_URL=http://localhost:1234/v1/chat/completions
```

**Setup:**
1. Download LM Studio: https://lmstudio.ai/
2. Load any GGUF model
3. Start local server

---

## 📊 Provider Comparison

### Speed Benchmark (Tokens/Second)

| Provider | Speed | Notes |
|----------|-------|-------|
| Groq | 500-800 | ⚡ Fastest |
| Gemini Flash | 200-400 | Very fast |
| Claude | 80-120 | Fast |
| OpenAI | 60-100 | Moderate |
| Ollama (Local) | 20-50 | Depends on hardware |

### Cost Comparison (per 1M tokens)

| Provider | Input | Output |
|----------|-------|--------|
| Groq | $0.10 | $0.10 |
| Gemini Flash | $0.15 | $0.60 |
| Claude Haiku | $0.25 | $1.25 |
| GPT-3.5 | $0.50 | $1.50 |
| GPT-4o | $5.00 | $15.00 |
| Ollama | **FREE** | **FREE** |

---

## 🔄 Switching Providers

Just edit your `.env` file and restart the server!

### Example: Switch from Groq to GPT-4

**Before (Groq):**
```env
LLM_API_KEY=gsk_YOUR_GROQ_KEY
LLM_MODEL=mixtral-8x7b-32768
LLM_API_URL=https://api.groq.com/openai/v1/chat/completions
```

**After (OpenAI):**
```env
LLM_API_KEY=sk-YOUR_OPENAI_KEY
LLM_MODEL=gpt-4o
LLM_API_URL=https://api.openai.com/v1/chat/completions
```

**Restart:**
```bash
# Stop server (Ctrl+C)
# Start again
python main.py
```

---

## 🎯 Recommended Configurations

### For Production (Best Quality):
```env
# OpenAI GPT-4o
LLM_API_KEY=sk-YOUR_OPENAI_KEY
LLM_MODEL=gpt-4o
LLM_API_URL=https://api.openai.com/v1/chat/completions
```

### For Development (Fast & Free):
```env
# Groq
LLM_API_KEY=gsk_YOUR_GROQ_KEY
LLM_MODEL=mixtral-8x7b-32768
LLM_API_URL=https://api.groq.com/openai/v1/chat/completions
```

### For Long Documents (Max Context):
```env
# Gemini Pro 1.5 (1M tokens!)
LLM_API_KEY=YOUR_GEMINI_KEY
LLM_MODEL=gemini-1.5-pro
LLM_API_URL=https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent
```

### For Privacy (Local):
```env
# Ollama
LLM_API_KEY=dummy_key
LLM_MODEL=llama3.1
LLM_API_URL=http://localhost:11434/v1/chat/completions
```

---

## 🆘 Troubleshooting

### Error: "API key invalid"
- Check your API key in `.env`
- Verify key is valid on provider's website
- Make sure there are no extra spaces

### Error: "Model not found"
- Check model name matches provider's format
- Verify model is available on your account
- Try a different model

### Error: "Connection refused" (Local LLMs)
- Make sure Ollama/LM Studio is running
- Check the port number matches
- Try `http://127.0.0.1` instead of `localhost`

---

## 💡 Best Practices

### 1. Use Different Providers for Different Tasks

```env
# Fast responses for chat
LLM_MODEL=llama-3.1-8b-instant  # Groq

# Complex analysis
LLM_MODEL=gpt-4o  # OpenAI

# Long documents
LLM_MODEL=gemini-1.5-pro  # Google
```

### 2. Set Up Fallbacks

Keep multiple API keys configured:
- Primary: Groq (fast, free)
- Fallback 1: OpenRouter (reliable)
- Fallback 2: Ollama (local, always available)

### 3. Monitor Usage

Check your usage on provider dashboards:
- Groq: https://console.groq.com/usage
- OpenAI: https://platform.openai.com/usage
- OpenRouter: https://openrouter.ai/activity

---

## 📝 Complete .env Template

```env
# ========================================
# Universal LLM Configuration
# ========================================

# Choose your provider (uncomment one):

# 1. GROQ (Current - Fast & Free)
LLM_API_KEY=gsk_YOUR_GROQ_KEY
LLM_MODEL=mixtral-8x7b-32768
LLM_API_URL=https://api.groq.com/openai/v1/chat/completions

# 2. OPENAI (Best Quality)
# LLM_API_KEY=sk-YOUR_OPENAI_KEY
# LLM_MODEL=gpt-4o
# LLM_API_URL=https://api.openai.com/v1/chat/completions

# 3. GOOGLE GEMINI (Long Context)
# LLM_API_KEY=YOUR_GEMINI_KEY
# LLM_MODEL=gemini-1.5-pro
# LLM_API_URL=https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent

# 4. ANTHROPIC CLAUDE (Smart Reasoning)
# LLM_API_KEY=sk-ant-YOUR_CLAUDE_KEY
# LLM_MODEL=claude-3-5-sonnet-20241022
# LLM_API_URL=https://api.anthropic.com/v1/messages

# 5. OPENROUTER (100+ Models)
# LLM_API_KEY=sk-or-YOUR_OPENROUTER_KEY
# LLM_MODEL=anthropic/claude-3.5-sonnet
# LLM_API_URL=https://openrouter.ai/api/v1/chat/completions

# 6. OLLAMA (Local - Free)
# LLM_API_KEY=dummy_key
# LLM_MODEL=llama3.1
# LLM_API_URL=http://localhost:11434/v1/chat/completions

# Optional Parameters
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2048

# MongoDB Configuration
# MONGODB_CONNECTION_STRING=mongodb://localhost:27017
# MONGODB_PERFORMANCE_DATABASE=your_database
```

---

## ✅ Summary

Your system now supports:
- ✅ OpenAI (GPT-4, GPT-3.5)
- ✅ Google Gemini (1M context!)
- ✅ Groq (500+ tokens/sec!)
- ✅ Anthropic Claude
- ✅ OpenRouter (100+ models)
- ✅ Ollama (Local, free)
- ✅ LM Studio (Local, free)
- ✅ Any OpenAI-compatible API

**Just change 3 lines in `.env` to switch providers!** 🚀

