import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def create_llm():

    load_dotenv(
        ROOT / ".env",
        override=True,
    )

    provider = os.getenv(
        "MARITIME_LLM_PROVIDER",
        "gemini",
    ).strip().lower()

    if provider == "gemini":

        from langchain_google_genai import (
            ChatGoogleGenerativeAI,
        )

        api_key = os.getenv("GEMINI_API_KEY")
        model = os.getenv("MARITIME_LLM_MODEL")

        if not api_key:
            raise RuntimeError(
                "Gemini credentials are not configured."
            )

        if not model:
            raise RuntimeError(
                "Select an available free-tier Gemini model."
            )

        return ChatGoogleGenerativeAI(
            model=model,
            google_api_key=api_key,
            temperature=0,
            timeout=30,
            max_retries=1,
            vertexai=False,
        )

    if provider == "openai":

        from langchain_openai import ChatOpenAI

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "OpenAI credentials are not configured."
            )

        options = {
            "model": os.getenv(
                "MARITIME_LLM_MODEL",
                "gpt-4.1-mini",
            ),
            "api_key": api_key,
            "temperature": 0,
            "timeout": 30,
            "max_retries": 1,
        }

        base_url = os.getenv(
            "MARITIME_LLM_BASE_URL"
        )

        if base_url:
            options["base_url"] = base_url

        return ChatOpenAI(**options)

    raise ValueError("Unsupported LLM provider")
