import sys
import os

# ensure project root is on sys.path so `backend` package can be imported when running this script
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from fastapi.testclient import TestClient
import backend.main as appmod

client = TestClient(appmod.app)

resp = client.get('/api/health')
print('status_code:', resp.status_code)
print(resp.json())

# Now test a chat request to see how LLMService behaves when API key is present/invalid
chat_payload = {
    "message": "Show me the latest records from daily_metrics",
    "history": []
}
resp2 = client.post('/api/chat', json=chat_payload)
print('chat status:', resp2.status_code)
print(resp2.json())
