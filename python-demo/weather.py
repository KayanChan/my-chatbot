import os
import json
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "获取指定城市的当前天气信息",
        "parameters": {
            "type": "object",
            "properties": {
                "latitude": {"type": "number", "description": "指定城市的纬度"},
                "longitude": {"type": "number", "description": "指定城市的经度"},
            },
            "required": ["latitude", "longitude"]
        },
        "strict": True
    }
}]

def get_weather(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {"latitude": latitude, "longitude": longitude, "current_weather": True}
    try:
        response = requests.get(url, params=params)
        data = response.json()
        # 序列化
        return json.dumps(
            data["current_weather"],
            ensure_ascii=False,  # 保留中文，节省Token，默认中文会转成 \u676d\u5dde 占用大量Token
            separators=(',', ':'), # 去掉空格，压缩体积
            default=str  # 遇到无法序列化的对象（如datetime），自动转字符串，防止崩溃
        )
    except Exception:
        return "无法获取天气信息"

TOOL_EXECUTORS = {"get_weather": get_weather}

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url="https://ark.cn-beijing.volces.com/api/v3"
)

messages = [
    {"role": "system", "content": "你是一个友好的AI助手"},
    {"role": "user", "content": "今天广州天气如何？"}
]

response = client.chat.completions.create(
    model="doubao-seed-1-8-251228",
    messages=messages,
    tools=TOOLS,
    tool_choice="auto"
)

message = response.choices[0].message

if message.tool_calls:
    tool_call = message.tool_calls[0]
    func_name = tool_call.function.name
    func_args = json.loads(tool_call.function.arguments)

    # 执行工具
    weather_result = TOOL_EXECUTORS[func_name](func_args["latitude"], func_args["longitude"])

    # 追加消息
    messages.append(message)  # 助手返回的 tool_calls 消息
    messages.append({
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": weather_result
    })

    # 第二次请求，让模型生成最终回答
    second_response = client.chat.completions.create(
        model="doubao-seed-1-8-251228",
        messages=messages
    )
    print(second_response.choices[0].message.content)
else:
    print(message.content)