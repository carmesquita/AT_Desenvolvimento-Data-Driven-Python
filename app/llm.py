import os
from langchain_openai import ChatOpenAI

#modelo de linguagem usado na sumarização e na narraçãos
model = ChatOpenAI(
    model="nvidia/nemotron-3.5-lightning:free",
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
    temperature=0
)