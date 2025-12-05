# ADDED FOR OLLAMA SUPPORT

import requests
from typing import List, Dict, Optional
from .base import BaseLLM


class OllamaLLM(BaseLLM):
    """
    LLM wrapper for Ollama-based models (like Llama 3).
    """

    def __init__(self, model: str, host: str = "http://localhost:11434"):
        self.model = model
        self.host = host.rstrip("/")  # remove trailing slash if exists

    def format_message(self, role: str, content: str) -> Dict[str, str]:
        """
        For Ollama, we only use the content as a single full prompt.
        """
        return {"role": role, "content": content}

    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_output_tokens: Optional[int] = None
    ) -> str:

        # Merge all messages into a single prompt (Ollama-style)
        prompt = ""
        for msg in messages:
            prompt += f"{msg['role'].upper()}: {msg['content']}\n\n"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "options": {
                "temperature": temperature
            }
        }

        # If user specified max tokens
        if max_output_tokens:
            payload["options"]["num_predict"] = max_output_tokens

        # Send request to Ollama local server
        response = requests.post(
            f"{self.host}/api/generate",
            json=payload,
            timeout=600
        )

        if response.status_code != 200:
            raise RuntimeError(f"Ollama API error: {response.text}")

        data = response.json()

        # Ollama returns streaming responses; final text is in "response"
        return data.get("response", "")
