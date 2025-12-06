from pathlib import Path
from typing import Literal, Any
from llama_cpp import Llama
import instructor
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

class LLMLoader:
    def __init__(
        self,
        mode: Literal["local", "gemini"] = "local",
        local_model_path: str = r"D:/LLM Project Handouts/models/deepseek-r1-distill-qwen-1.5b-q4_k_m.gguf",
        gemini_model_name: str = "gemini-2.5-flash"
    ):
        self.mode = mode.lower()
        self.local_model_path = Path(local_model_path)
        self.gemini_model_name = gemini_model_name

        self.llm = None        # for local
        self.client = None     # unified client (instructor-patched)

    def load(self):
        if self.mode == "local":
            self._load_local()
        elif self.mode == "gemini":
            self._load_gemini()
        else:
            raise ValueError("mode must be 'local' or 'gemini'")

    def _load_local(self):
        if not self.local_model_path.exists():
            raise FileNotFoundError(f"Model not found: {self.local_model_path}")

        self.llm = Llama(
            model_path=str(self.local_model_path),
            n_ctx=4096,
            n_threads=6,
            n_batch=512,
            use_mlock=True,
            verbose=False
        )

        # Patch llama-cpp to return structured JSON like OpenAI
        self.client = instructor.from_openai(
            self.llm.create_chat_completion_openai_v1,
            mode=instructor.Mode.JSON_SCHEMA
        )

    def _load_gemini(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Set GEMINI_API_KEY in .env file!")

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(self.gemini_model_name)

        # Patch Gemini with instructor → structured output magic
        self.client = instructor.from_gemini(
            client=model,
            mode=instructor.Mode.GEMINI_JSON
        )

    def get_client(self):
        """Returns the instructor-patched client (works same way for both)"""
        if self.client is None:
            self.load()
        return self.client

    def __repr__(self):
        return f"<LLMLoader mode={self.mode.upper()}>"