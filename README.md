# Doubao Agent Demo

基于火山方舟 v3 Responses API 的多工具智能 Agent Demo，支持：
- 基础对话
- 自定义函数调用（时间、计算器）
- 内置联网搜索（需账号开通 `web_search`）
- 多工具串联执行（ReAct 循环）
- 多轮对话记忆
- 轻量任务规划

## 1. 环境要求

- Python 3.13+
- 已开通火山方舟模型服务
- 已获取 `ARK_API_KEY`

## 2. 安装依赖

使用你自己的 Python 环境后，安装依赖：

```bash
pip install openai python-dotenv
```

## 3. 配置说明

在项目根目录创建 `.env`：

```env
ARK_API_KEY=your_api_key
ARK_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
ARK_MODEL=deepseek-v3-2-251201
AGENT_MAX_MEMORY_TURNS=10
AGENT_MAX_STEPS=8
AGENT_STREAM_OUTPUT=true
```

说明：
- `ARK_API_KEY`：必填
- `ARK_BASE_URL`：默认已配置，可按需修改
- `ARK_MODEL`：模型名
- `AGENT_MAX_MEMORY_TURNS`：记忆轮数上限
- `AGENT_MAX_STEPS`：单次请求最大工具循环步数
- `AGENT_STREAM_OUTPUT`：是否流式输出（`true/false`）

## 4. 运行方式

```bash
python3 main.py
```

启动后可输入问题，输入 `exit` 或 `quit` 退出。

## 5. 测试案例

### Day2：函数调用
- `现在几点了？`
- `3*5+10 等于多少？`
- `你好，你是谁？`

### Day3：联网搜索
- `北京今天天气怎么样？`
- `今天有什么热点新闻？`

> 若出现 `ToolNotOpen`，请先在火山控制台开通 `web_search`。

### Day4：多工具串联
- `现在几点了？帮我用当前分钟计算 100 减分钟数等于多少`
- `查一下今天北京气温，帮我算气温乘以 2 是多少`

### Day5：对话记忆
- `我叫张三` -> `我是谁？`
- `我喜欢Python` -> `我喜欢什么语言？`
- `现在几点了？` -> `刚才的时间是哪个时区？`

### Day6：轻量任务规划
- `帮我做一份 Python 入门 7 天学习计划`
- `帮我查今天3个热点新闻并整理成简短总结`

## 6. 项目结构

```text
.
├── main.py            # 入口与交互循环
├── agent.py           # Agent 主流程（ReAct 循环）
├── tools.py           # 工具定义、执行与调用策略
├── memory.py          # 记忆提取与记忆问答
├── planner.py         # 任务规划检测与规划提示生成
├── planner_config.py  # 规划规则与模板配置
├── config.py          # 统一配置读取
└── specs/task-step.md # 7 天任务需求文档
```

## 7. 已知限制

- `web_search` 依赖账号能力开通
- 规划能力为轻量策略型，不是完整工作流引擎
- 记忆抽取目前为规则驱动，可继续扩展为模型抽取
