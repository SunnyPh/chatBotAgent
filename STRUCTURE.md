# 项目结构文档

## 1. 目录结构

本项目采用了模块化、分层的目录结构，以提高代码的可维护性和可扩展性。

```
langchain_agent_project/
├── langchain_agent/           # 核心源码包
│   ├── __init__.py
│   ├── core/                  # 核心业务逻辑
│   │   ├── __init__.py
│   │   ├── config.py          # 配置管理 (Env, Constants)
│   │   └── agent.py           # Agent 定义与构造 (AgentExecutor)
│   ├── tools/                 # 工具定义
│   │   ├── __init__.py
│   │   └── definitions.py     # 具体工具函数 (WebSearch, Calculator 等)
│   ├── services/              # 业务服务层
│   │   ├── __init__.py
│   │   └── chat_service.py    # 聊天业务逻辑 (Memory Management, Agent Interaction)
│   └── interfaces/            # 交互接口层
│       ├── __init__.py
│       ├── cli/               # 命令行接口
│       │   ├── __init__.py
│       │   └── app.py         # CLI 应用程序入口
│       └── telegram/          # Telegram Bot 接口
│           ├── __init__.py
│           └── bot.py         # Bot 实现与消息处理
├── run_cli.py                 # CLI 启动脚本
├── run_telegram.py            # Telegram Bot 启动脚本
├── .env                       # 环境变量配置文件
├── requirements.txt           # 项目依赖
└── README.md                  # 项目说明
```

## 2. 模块职责说明

### Core (`langchain_agent/core`)
- **config.py**: 负责加载环境变量 (`.env`)，定义全局配置类 `Config`，集中管理 API Key、模型参数等。
- **agent.py**: 负责 Agent 的构建与初始化，定义 System Prompt (Persona)，组装 LLM、Tools 和 Memory，返回 `AgentExecutor` 实例。

### Tools (`langchain_agent/tools`)
- **definitions.py**: 定义所有可供 Agent 调用的工具函数，如 `web_search`, `read_text_file`, `get_time` 等。每个工具都通过 `@tool` 装饰器注册。

### Services (`langchain_agent/services`)
- **chat_service.py**: 封装与 Agent 的交互逻辑。
    - 处理特殊命令 (`/show_memories`, `/save_memories` 等)。
    - 管理 Agent 的记忆持久化 (JSON 读写)。
    - 提供统一的 `send2Agent` 接口供不同 Interface 调用。

### Interfaces (`langchain_agent/interfaces`)
- **cli/app.py**: 命令行交互界面的具体实现，处理标准输入输出。
- **telegram/bot.py**: Telegram Bot 的具体实现，处理 Webhook/Polling、消息路由和 Markdown 渲染。

## 3. 命名与代码规范

- **文件与目录**: 全部采用小写字母 + 下划线 (`snake_case`)，如 `chat_service.py`, `run_cli.py`。
- **类名**: 采用大驼峰命名法 (`CamelCase`)，如 `Config`, `AgentExecutor`。
- **函数与变量**: 采用小写字母 + 下划线 (`snake_case`)，如 `create_agent_executor`, `send2Agent`。
- **导入路径**: 使用绝对导入 (Absolute Import) 以避免歧义。
    - 推荐: `from langchain_agent.core.config import Config`
    - 避免: `import config` (容易与标准库冲突或路径混乱)

## 4. 导入示例

在重构后的结构中，引用项目内模块的方式如下：

**引用配置:**
```python
from langchain_agent.core.config import Config
print(Config.MODEL_NAME)
```

**引用服务:**
```python
from langchain_agent.services.chat_service import send2Agent
response = send2Agent("Hello")
```

**引用工具:**
```python
from langchain_agent.tools.definitions import get_tools
tools = get_tools()
```

## 5. 启动方式

- **启动命令行版:**
  ```bash
  python run_cli.py
  ```

- **启动 Telegram Bot:**
  ```bash
  python run_telegram.py
  ```
