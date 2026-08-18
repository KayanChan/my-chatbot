import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url="https://ark.cn-beijing.volces.com/api/v3"
)

stream = client.chat.completions.create(
    model="doubao-seed-1-8-251228",
    messages=[
        {"role": "system", "content": "你是一个友好的AI助手"},
        {"role": "user", "content": "用三句话解释什么是RAG技术"}
    ],
    stream=True
)

# 处理流式响应
for chunk in stream:
    delta = chunk.choices[0].delta
    # 处理思维链内容 (reasoning_content)，不确定使用的模型是否支持思维链
    reasoning = getattr(delta, 'reasoning_content', None)
    if reasoning:
        print(reasoning, end="")
    # 处理最终回答内容 (content)
    content = getattr(delta, 'content', None)
    if content:
        print(content, end="")