
import requests


class OllamaClient:
    def __init__(
        self,
        model="qwen2.5-coder:3b",
        base_url="http://localhost:11434"
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")

    def generate(self, prompt):
        url = f"{self.base_url}/api/chat"

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False
        }

        response = requests.post(
            url,
            json=payload,
            timeout=180
        )

        response.raise_for_status()
        print(response)
        result = response.json()

        return result["message"]["content"]
