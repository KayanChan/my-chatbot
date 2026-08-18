import os
import json
import asyncio
import httpx  # 异步 HTTP 客户端（替代 requests）
from dotenv import load_dotenv
from openai import AsyncOpenAI  # 改用异步客户端

load_dotenv()

TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_weather_async",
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

# 异步版本的获取天气函数（使用 httpx.AsyncClient）
async def get_weather_async(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {"latitude": latitude, "longitude": longitude, "current_weather": True}
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()  # 如果状态码非200，抛出异常
            data = response.json()
            return json.dumps(
                data["current_weather"],
                ensure_ascii=False,
                separators=(',', ':'),
                default=str
            )
    except Exception as e:
        print(f"⚠️ 天气查询失败 (纬度{latitude}, 经度{longitude}): {e}")
        return "无法获取天气信息"

TOOL_EXECUTORS_ASYNC = {"get_weather_async": get_weather_async}

# 初始化异步客户端
async_client = AsyncOpenAI(
    api_key=os.getenv("API_KEY"),
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    timeout=30.0  # 可适当调整全局超时
)
async def main():
    # 初始消息
    messages = [
        {"role": "user", "content": "北京和上海今天天气怎么样？"}
    ]

    # 第一次调用：让模型决定是否调用工具
    response = await async_client.chat.completions.create(
        model="doubao-seed-1-8-251228",
        messages=messages,
        tools=TOOLS,
        tool_choice="auto"
    )

    message = response.choices[0].message

    if message.tool_calls:
        # 1. 并发执行所有工具调用
        print(f"📞 准备并发执行 {len(message.tool_calls)} 个工具调用")

        # 创建所有异步任务
        tasks = []
        for tool_call in message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            print(f"  调用 {func_name}, 参数: {func_args}")

            # 从映射中获取异步执行函数
            executor = TOOL_EXECUTORS_ASYNC[func_name]
            # 将参数解包传入
            tasks.append(executor(**func_args))

        # 并发执行所有任务（使用 return_exceptions=True 防止一个失败拖垮全部）
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 2. 将结果组装成 tool 消息（注意要匹配 tool_call_id）
        messages.append(message)  # 先加入模型的原始调用请求

        for idx, tool_call in enumerate(message.tool_calls):
            result_content = results[idx]
            # 如果结果是异常，转为字符串
            if isinstance(result_content, Exception):
                result_content = f"执行工具时出错: {result_content}"
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result_content
            })

        # 3. 第二次调用：让模型根据工具结果生成最终回复
        second_response = await async_client.chat.completions.create(
            model="doubao-seed-1-8-251228",
            messages=messages
        )
        print("\n✅ 最终回答:")
        print(second_response.choices[0].message.content)
    else:
        # 如果模型直接回复了文本
        print(message.content)

# 启动异步主函数
if __name__ == "__main__":
    asyncio.run(main())