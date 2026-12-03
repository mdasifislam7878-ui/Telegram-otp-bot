import os
from agentphone import AgentPhone

# Keep AGENTPHONE_API_KEY and PUBLIC_URL in environment variables
client = AgentPhone(api_key=os.environ["AGENTPHONE_API_KEY"])
public_url = os.environ["PUBLIC_URL"].rstrip("/")  # e.g. https://your-app.onrender.com

result = client.webhooks.set(url=f"{public_url}/webhook")
print(result)  # may contain the signing secret; use it as WEBHOOK_SECRET
