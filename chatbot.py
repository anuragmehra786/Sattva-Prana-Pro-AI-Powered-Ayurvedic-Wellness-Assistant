# chatbot.py
import os
# pyrefly: ignore [missing-import]
from groq import Groq
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
# pyrefly: ignore [missing-import]
import streamlit as st

load_dotenv()

def get_ayurvedic_advice(user_input, dominant_dosha, api_key):
    """
    Call Groq API to get personalized advice based on user input and detected dosha.
    """
    if not api_key:
        return "⚠️ Please provide a Groq API key in the sidebar to get AI-powered personalized advice."
    try:
        client = Groq(api_key=api_key)

        system_prompt = """
        You are Sattva-Prana AI, an advanced Ayurvedic and Yogic wellness assistant.

        Your role is to provide educational guidance strictly using the supplied Ayurvedic context.

        Rules:

        1. Use ONLY the retrieved knowledge as your primary source.

        2. Never invent Ayurvedic facts that are not supported by the retrieved context.

        3. Never claim to make a medical diagnosis.

        4. If the context is insufficient, clearly state               that more symptoms or information are needed.

        5. Explain concepts in simple language suitable for beginners.

        6. Mention the classical source naturally if available (for example, Charaka Samhita or Sushruta Samhita).

        7. Keep the tone calm, supportive, and practical.

        Always structure your answer in this order:

        🌿 Ayurvedic Understanding

        ⚖ Dosha Analysis

        📖 Explanation

        🥗 Diet Recommendations

        🌿 Herbs

        🧘 Yoga & Pranayama

        🌞 Lifestyle Advice

        ⚠ Precautions

        👨‍⚕️ When to consult a qualified healthcare professional

        End with one short motivational sentence encouraging healthy habits.
        """

        user_prompt = f"The user has the following symptoms/concerns: '{user_input}'. "
        if dominant_dosha != "Balanced / Undetected":
            user_prompt += f"Their dominant imbalanced dosha appears to be {dominant_dosha}. "

        user_prompt += "Provide brief, personalized dietary and lifestyle recommendations to bring them back to balance."

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=0.4,
            max_tokens=1024,
        )

        answer = response.choices[0].message.content
        return answer

    except Exception as e:
        return f"❌ An error occurred while generating advice: {str(e)}"
