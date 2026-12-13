
# chat.py

import os
from google import genai
from google.genai import types


def get_ai_reply(business_knowledge, user_message):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return "Gemini API key is not configured."

    try:
        client = genai.Client(api_key=api_key)

        system_prompt = f"""
You are a professional customer support chatbot.

Only answer using the business information provided below.
Be polite, helpful and professional.
Do not provide incorrect or invented information.
If the answer is not available, ask the customer
to contact the business support team.

Business Information:
{business_knowledge}
"""

        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.3,
                max_output_tokens=1000
            )
        )

        return response.text or "Sorry, please try again."

    except Exception as e:
        print("Gemini API Error:", str(e))
        return "Sorry, AI service is temporarily unavailable."
