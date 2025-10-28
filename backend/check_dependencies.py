"""
Quick verification script - Run this to check if everything is installed correctly
"""

import sys

print("=" * 60)
print("Aristotle-I Agent - Dependency Check")
print("=" * 60)
print()

# Check Python version
print(f"✓ Python version: {sys.version}")
print()

# Check each dependency
dependencies = [
    ("fastapi", "FastAPI web framework"),
    ("uvicorn", "ASGI server"),
    ("pymongo", "MongoDB driver"),
    ("httpx", "HTTP client"),
    ("pydantic", "Data validation"),
    ("langchain", "LangChain framework"),
    ("langchain_groq", "Groq integration"),
    ("langgraph", "LangGraph agent framework"),
    ("langchain_community", "LangChain community"),
    ("langchain_core", "LangChain core"),
]

missing = []
installed = []

for module_name, description in dependencies:
    try:
        __import__(module_name)
        print(f"✓ {module_name:20s} - {description}")
        installed.append(module_name)
    except ImportError:
        print(f"✗ {module_name:20s} - {description} [MISSING]")
        missing.append(module_name)

print()
print("=" * 60)

if missing:
    print(f"❌ Missing {len(missing)} dependencies:")
    print()
    print("Run this command to install:")
    print()
    print("    pip install -r requirements.txt")
    print()
    print("Or install individually:")
    print()
    print(f"    pip install {' '.join(missing)}")
    print()
else:
    print("✅ All dependencies installed successfully!")
    print()
    print("You can now start the server:")
    print()
    print("    python main.py")
    print()

print("=" * 60)

