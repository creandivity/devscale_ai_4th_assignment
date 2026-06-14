import os

from agents.extensions.models.any_llm_model import AnyLLMModel
from dotenv.main import load_dotenv

load_dotenv()

model = AnyLLMModel(api_key=os.environ["OPENROUTER_API_KEY"], base_url=os.environ["OPENROUTER_BASE_URL"], model="openrouter/x-ai/grok-4.3")