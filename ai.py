import requests

def get_ai_reply(knowledge, user_message):
    prompt = f"""
You are a customer support chatbot.

Business knowledge:
{knowledge}

User question:
{user_message}

Answer professionally and shortly.
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }
    )

    return response.json()["response"]
