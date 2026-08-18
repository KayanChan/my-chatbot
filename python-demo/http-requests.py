import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("API_KEY")

if not api_key:
    raise ValueError("未找到 API_KEY，请检查 .env 文件")

# 原生requests需要补全完整路径，需要拼接 /chat/completions
url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

data = {
    "model": "doubao-seed-1-8-251228",
    "messages": [{"role": "user", "content": "你好"}]
}

try:
    response = requests.post(url, headers=headers, json=data, timeout=10)
    print(f"状态码: {response.status_code}")

    # 获取响应文本（用于调试）
    response_text = response.text
    print(f"响应内容（前200字符）: {response_text[:200]}")

    # 如果状态码不是 2xx，可能不是 JSON
    response.raise_for_status()  # 如果状态码>=400，会抛出异常

    # 解析 JSON
    result = response.json()
    answer = result['choices'][0]['message']['content']
    print(answer)

except requests.exceptions.HTTPError as e:
    print(f"HTTP 错误: {e}")
    print(f"响应内容: {response.text}")  # 显示服务端返回的错误页面或信息
except requests.exceptions.JSONDecodeError as e:
    print(f"JSON 解析失败，响应不是 JSON 格式。完整响应:\n{response.text}")
except requests.exceptions.RequestException as e:
    print(f"请求异常: {e}")