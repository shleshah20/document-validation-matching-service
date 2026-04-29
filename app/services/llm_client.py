import os
import json
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

OPENAI_URL = "https://api.openai.com/v1/chat/completions"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

PROVIDER = os.getenv("LLM_PROVIDER", "openai")
TIMEOUT = 10


def build_prompt(description: str, catalog: list) -> str:
    return f"""
You are a commodity classification expert.

Task:
Given a product description, select the best matching HS code from the catalog.

Rules:
- Only choose from provided catalog
- Return JSON ONLY
- Confidence must be between 0 and 1
- If unsure, return match_confidence < 0.7

Catalog:
{json.dumps(catalog, indent=2)}

Product Description:
"{description}"

Output format:
{{
  "matched_code": "string or null",
  "match_confidence": float,
  "rationale": "short explanation",
  "source": "llm_match"
}}
"""


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=5))
async def call_llm(description: str, catalog: list) -> dict:
    prompt = build_prompt(description, catalog)

    headers = {
        "Authorization": f"Bearer {os.getenv('OPENAI_API_KEY') if PROVIDER=='openai' else os.getenv('GROQ_API_KEY')}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": "gpt-4o-mini" if PROVIDER == "openai" else "llama3-8b-8192",
        "messages": [
            {"role": "system", "content": "Return only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
    }

    url = OPENAI_URL if PROVIDER == "openai" else GROQ_URL

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"]

        return safe_json_parse(content)