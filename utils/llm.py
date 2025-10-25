from langchain_openai import ChatOpenAI
from .config import config

Teacher_config = config.Teacherllm["default"]

llm = ChatOpenAI(
    model=Teacher_config.model,
    api_key=Teacher_config.api_key,
    base_url=Teacher_config.base_url,
    temperature=0.0,
    top_p=0.9,
    frequency_penalty = 1.2,
    max_tokens = 4096
)

