# AI 学习项目

| github仓库地址：https://github.com/KayanChan/ai-project

## 30分钟快速上手
### Python
- [x] 第一次API调用
- [x] 搭建带界面的AI聊天机器人
    - 登录[Streamlit Cloud](https://streamlit.io/)，用Github账号登录
    - 新建GitHub仓库，上传 `chatbot.py` 和 `requirements.txt`
    - 访问 [share.streamlit.io](https://share.streamlit.io/deploy) 创建应用，选择仓库，选择分支，选择文件名，点击创建
    - 在 Streamlit Cloud 的 `App settings - Secrets` 管理中填入`API Key = "xxx"`
    - 即可在线访问[AI聊天机器人应用](https://kayanchan-ai.streamlit.app/)

### 开发环境搭建
- 安装Python环境
    ```bash
    # 方法1：官网下载（推荐）
    # 访问 https://www.python.org/downloads/
    # 下载 Python 3.11.x Windows installer (64-bit)
    # ⚠️ 安装时必须勾选 "Add Python to PATH"！

    # 方法2：Microsoft Store（更简单）
    # 直接搜索 "Python 3.11" 安装

    # 验证安装
    python --version   # 输出 Python 3.11.x
    pip --version      # 输出 pip xx.x
    ###
    ```
- 配置 pip 国内镜像源
    ```bash
    # 清华大学源（最稳定，首推）
    pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple/
    pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn

    # 阿里云源（备用）
    # pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/

    # 豆瓣源（备用，可能不稳定）
    # pip config set global.index-url https://pypi.doubanio.com/simple/

    # 验证
    pip config list
    ```
