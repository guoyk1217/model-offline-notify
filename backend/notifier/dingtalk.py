import requests
import json
from backend.config import settings

class DingTalkNotifier:
    def __init__(self, webhook: str = None):
        self.webhook = webhook or settings.DINGTALK_WEBHOOK

    def send_markdown(self, title: str, text: str) -> bool:
        if not self.webhook:
            print("Warning: DINGTALK_WEBHOOK is not set, notification skipped.")
            return False
            
        headers = {'Content-Type': 'application/json'}
        payload = {
            "msgtype": "markdown",
            "markdown": {
                "title": title,
                "text": text
            }
        }
        
        try:
            response = requests.post(self.webhook, headers=headers, data=json.dumps(payload), timeout=10)
            response.raise_for_status()
            res_data = response.json()
            if res_data.get("errcode") == 0:
                return True
            else:
                print(f"DingTalk error: {res_data}")
                return False
        except Exception as e:
            print(f"Failed to send DingTalk notification: {e}")
            return False

notifier = DingTalkNotifier()
