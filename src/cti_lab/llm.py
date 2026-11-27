"""Cliente LLM vía API OpenAI-compatible de Ollama."""
import os
from openai import OpenAI

BASE_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/v1")
DEFAULT_MODEL = os.getenv("CTI_MODEL", "llama3.2")


def get_client() -> OpenAI:
    return OpenAI(base_url=BASE_URL, api_key="ollama", timeout=120, max_retries=1)


def chat(messages, model=DEFAULT_MODEL, temperature=0.0, json_mode=False, client=None) -> str:
    client = client or get_client()
    kw = {"response_format": {"type": "json_object"}} if json_mode else {}
    r = client.chat.completions.create(model=model, messages=messages,
                                       temperature=temperature, max_tokens=512, **kw)
    return r.choices[0].message.content