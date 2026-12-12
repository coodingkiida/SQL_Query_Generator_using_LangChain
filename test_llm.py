
from llm_helper import LLMHelper


llm = LLMHelper()

response = llm.generate_response(
    "Explain MySQL in two sentences."
)

print(response)
