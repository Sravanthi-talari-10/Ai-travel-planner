"""
Wraps the LLM call so the rest of the app doesn't care whether a real
OpenAI key is configured. Without a key, callers get a clearly-labeled
mock response so the app is still fully demoable offline.
"""
import os
import json


def has_llm():
    return bool(os.environ.get("OPENAI_API_KEY"))


def call_llm(system_prompt: str, user_prompt: str, json_mode: bool = False):
    """
    Returns (text, is_mock).
    If json_mode=True, the caller expects `text` to be a JSON string.
    """
    if not has_llm():
        return None, True

    try:
        from openai import OpenAI

        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        kwargs = {}
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            **kwargs,
        )
        return response.choices[0].message.content, False
    except Exception as e:
        print(f"[llm_service] LLM call failed, falling back to mock: {e}")
        return None, True
