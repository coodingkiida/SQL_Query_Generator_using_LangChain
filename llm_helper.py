
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


class LLMHelper:

    def __init__(self):

        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("Gemini API key not found!")

        self.llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            google_api_key=api_key
        )

    def generate_response(self, prompt):

        response = self.llm.invoke(prompt)

        return response.text
