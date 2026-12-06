import json
import os
import time

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = "openai/gpt-oss-120b"

_client = None


def _get_api_key():
    key = os.getenv("GROQ_API_KEY")  # local: .env file
    if key:
        return key
    try:
        import streamlit as st
        return st.secrets["GROQ_API_KEY"]  # deployed: Streamlit secrets
    except Exception:
        return None


def _get_client():
    global _client
    if _client is None:  # created only on first use
        key = _get_api_key()
        if not key:
            raise ValueError("GROQ_API_KEY not found. Set it in .env or in Streamlit secrets.")
        _client = Groq(api_key=key)
    return _client


def _call(**kwargs):
    client = _get_client()
    for attempt in range(3):  # retry with 1s then 2s wait
        try:
            return client.chat.completions.create(model=MODEL, **kwargs)
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def chat(system_prompt, user_message, temperature=0.7):
    response = _call(
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    )
    return response.choices[0].message.content.strip()


def chat_json(system_prompt, user_message, temperature=0.2):
    response = _call(
        temperature=temperature,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    )
    return json.loads(response.choices[0].message.content)