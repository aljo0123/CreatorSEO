from dotenv import load_dotenv
import os
import requests

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "OPENROUTER_API_KEY not found. Check your .env file."
    )

URL = "https://openrouter.ai/api/v1/chat/completions"


def ask_ai(prompt):

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "CreateSEO"
    }

    data = {
        "model": "openrouter/free",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.7,
        "max_tokens": 4000
    }

    try:
        response = requests.post(
            URL,
            headers=headers,
            json=data,
            timeout=(15, 240)
        )

        response.raise_for_status()

        result = response.json()

        if "choices" not in result or not result["choices"]:
            raise RuntimeError("AI returned an empty response.")

        message = result["choices"][0].get("message") or {}
        content = message.get("content")

        if not content:
            raise RuntimeError("AI returned an empty response.")

        return content

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "AI request timed out. Please try again."
        )

    except requests.exceptions.RequestException as e:
        raise RuntimeError(
            f"AI request failed: {str(e)}"
        )