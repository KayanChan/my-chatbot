import os
import json
import random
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
}, {
        "type": "function",
        "function": {
            "name": "search_hotels_async",
            "description": "根据城市名称和预算推荐酒店",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市中文名，如北京"},
                    "budget": {"type": "number", "description": "每晚预算上限（元）"}
                },
                "required": ["city", "budget"],
                "additionalProperties": False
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

# 模拟酒店搜索API
async def search_hotels_async(city, budget):
    # 模拟网络请求延迟 (让 ReAct 循环感受真实的异步等待)
    await asyncio.sleep(1.2)

    # 1. 用城市名作为种子，确保同一城市多次调用返回一致的结果
    #    这样模型不会因为数据随机变化而感到困惑
    seed = hash(city) % 1000
    random.seed(seed)

    # 2. 根据预算确定酒店档次
    if budget < 200:
        hotel_names = ["如家精选", "汉庭优佳", "7天连锁", "莫泰168"]
        price_range = (int(budget * 0.75), int(budget * 0.98))
        star_level = "经济型"
    elif budget < 500:
        hotel_names = ["全季酒店", "亚朵酒店", "和颐至尚", "美居酒店"]
        price_range = (int(budget * 0.6), int(budget * 0.92))
        star_level = "舒适型"
    elif budget < 1000:
        hotel_names = ["皇冠假日", "希尔顿逸林", "万豪行政", "香格里拉"]
        price_range = (int(budget * 0.5), int(budget * 0.88))
        star_level = "豪华型"
    else:
        hotel_names = ["四季酒店", "半岛酒店", "文华东方", "丽思卡尔顿"]
        price_range = (int(budget * 0.45), int(budget * 0.85))
        star_level = "奢华型"

    # 3. 随机抽取 2~3 家酒店，生成推荐列表
    selected = random.sample(hotel_names, k=min(3, len(hotel_names)))
    recommendations = []
    for name in selected:
        price = random.randint(price_range[0], price_range[1])
        # 限制最低价格不低于 50 元，防止出现 0 元房
        price = max(50, price)
        recommendations.append({
            "name": name,
            "price": f"{price}元/晚",
            "rating": f"{round(random.uniform(4.0, 4.9), 1)}分",
            "address": f"{city}市{['朝阳区', '浦东新区', '天河区', '锦江区', '雁塔区'][random.randint(0, 4)]} {random.randint(1, 200)}号"
        })

    # 4. 返回结构化的 JSON 数据
    result = {
        "city": city,
        "budget": budget,
        "star_level": star_level,
        "total_found": len(recommendations),
        "recommendations": recommendations
    }
    return json.dumps(result, ensure_ascii=False)

TOOL_EXECUTORS_ASYNC = {"get_weather_async": get_weather_async, "search_hotels_async": search_hotels_async}

# ================= 3. 异步主引擎（ReAct 循环） =================
async def run_react_agent(user_query):

    # 初始化异步客户端
    async_client = AsyncOpenAI(
        api_key=os.getenv("API_KEY"),
        base_url="https://ark.cn-beijing.volces.com/api/v3",
        timeout=30.0  # 可适当调整全局超时
    )
    # 消息历史（注意：包含 System Prompt 效果更好）
    messages = [
        {"role": "system", "content": "你是一个旅行规划专家。你可以查询天气和推荐酒店，请根据用户需求合理调用工具。"},
        {"role": "user", "content": user_query}
    ]

    max_iterations = 5  # 防止死循环
    iteration = 0

    while iteration < max_iterations:
        iteration += 1
        print(f"\n🧠 【第 {iteration} 轮推理】" + "="*30)

        # 1. 请求模型（传入所有工具）
        response = await async_client.chat.completions.create(
            model="doubao-seed-1-8-251228",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )

        assistant_msg = response.choices[0].message
        # 将模型的回复先追加到历史中（无论它是要说话还是调工具）
        messages.append(assistant_msg)

        # 2. 判断模型是否要求调用工具
        if not assistant_msg.tool_calls:
            # 模型没有调工具，说明它认为信息足够，直接输出最终答案
            print("\n✅ 【最终回答】")
            print(assistant_msg.content)
            return  # 结束循环

        # 3. 模型要求调用工具（可能有多个并行）
        print(f"🔧 本轮需执行 {len(assistant_msg.tool_calls)} 个工具")

        # 构建并发任务
        tasks = []
        for tool_call in assistant_msg.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            print(f"   📞 调用 {func_name}, 参数: {func_args}")

            executor = TOOL_EXECUTORS_ASYNC[func_name]
            tasks.append(executor(**func_args))  # 解包参数

        # 并发执行所有工具（允许个别失败）
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 4. 将工具执行结果以 "tool" 角色追加到历史中
        for idx, tool_call in enumerate(assistant_msg.tool_calls):
            result_content = results[idx]
            if isinstance(result_content, Exception):
                result_content = f"执行出错: {result_content}"

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result_content)
            })
            # 打印简短的观察结果
            print(f"   📊 观察结果: {result_content[:50]}..." if len(str(result_content)) > 50 else f"   📊 观察结果: {result_content}")

        # 循环继续：模型将拿到工具返回的新数据，进行下一轮推理（可能再调工具，或者直接回答）

    # 如果达到最大迭代次数仍未结束，强制给出回答（兜底策略）
    print(f"\n⚠️ 达到最大推理轮次 {max_iterations}，强制结束。")
    final_response = await async_client.chat.completions.create(
        model="doubao-seed-1-8-251228",
        messages=messages,
        tool_choice="none"  # 强制不再调工具
    )
    print("\n🔄 【强制终止回答】")
    print(final_response.choices[0].message.content)

# ================= 4. 启动 =================
if __name__ == "__main__":
    query = "我想去北京玩3天，请查一下北京的天气，并推荐几家每晚500元以内的酒店。"
    asyncio.run(run_react_agent(query))