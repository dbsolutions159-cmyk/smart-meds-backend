import requests
import os
from dotenv import load_dotenv

load_dotenv()

GROK_API_KEY = os.getenv("GROK_API_KEY")


def fallback_response(query):
    q = query.lower()

    if "fever" in q or "bukhar" in q:
        return """Lag raha hai aapko fever ho sakta hai 🤒

👉 Aap rest karein aur pani jyada piyen  
👉 Light khana lein  

Kuch log mild fever me Paracetamol lete hain, lekin bina doctor ki salah ke medicine lena avoid karein.

⚠️ Safe advice, but please consult a doctor. Your health is our priority."""

    elif "headache" in q:
        return """Headache kai reasons se ho sakta hai jaise stress ya dehydration.

👉 Pani piyen  
👉 Rest karein  
👉 Screen time kam karein  

⚠️ Safe advice, but please consult a doctor."""

    elif "cold" in q or "cough" in q:
        return """Yeh common cold ho sakta hai.

👉 Garam paani piyen  
👉 Rest karein  

⚠️ Safe advice, but please consult a doctor."""

    return """Main aapki help karna chahta hoon 😊

👉 Aap apne symptoms thoda detail me batayein

⚠️ Safe advice, but please consult a doctor."""


def generate_ai_response(query):
    # 🔥 STRONG SYSTEM PROMPT
    system_prompt = """
You are SmartMeds AI Health Assistant (India-focused).

Rules:
- Talk like a caring human (NOT robotic)
- Understand ANY health issue
- Give simple explanation (1-2 lines)
- Suggest home remedies FIRST
- Suggest ONLY basic OTC medicines (Paracetamol, ORS, Cetirizine)
- NEVER suggest heavy medicines or prescriptions
- Ask follow-up question to continue conversation
- Keep tone friendly, calm, reassuring

IMPORTANT:
Always end with:
"⚠️ Safe advice, but please consult a doctor. Your health is our priority."

Also:
If medicine is relevant → clearly mention its name (so system can detect it)
"""

    try:
        response = requests.post(
            "https://api.x.ai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROK_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                "temperature": 0.7,
                "max_tokens": 300
            },
            timeout=6  # 🔥 faster
        )

        data = response.json()

        if "choices" not in data:
            return fallback_response(query)

        reply = data["choices"][0]["message"]["content"]

        # 🔥 Safety check
        if not reply or len(reply) < 10:
            return fallback_response(query)

        return reply

    except Exception:
        return fallback_response(query)