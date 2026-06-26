# 多Agent协作 Demo

基于 OpenAI API 自建的轻量级多Agent协作系统，无需依赖 CrewAI 等外部框架。

## 架构

```
Agent = 角色(Role) + 目标(Goal) + 背景故事(Backstory) + LLM配置
Task  = 任务描述 + 预期输出 + 分配给哪个Agent
Crew  = Agent集合 + Task集合 + 执行流程(顺序/分层)
```

### 执行流程

```
用户输入 → Task 1 (Agent A) → Task 2 (Agent B) → Task 3 (Agent C) → ...
            ↓                    ↓                    ↓
          输出A                输出A+B              输出A+B+C
          (传给下个Task)       (传给下个Task)         (最终汇总)
```

## 包含的Demo

| # | Demo | Agent数量 | 执行步骤 | 说明 |
|---|------|----------|---------|------|
| 1 | 软件开发团队 | 4 | 需求→架构→编码→审查 | 完整模拟功能开发流程 |
| 2 | 技术辩论队 | 3 | 正方→反方→主持人 | 技术选型的正反方辩论 |
| 3 | 项目复盘 | 3 | 数据→分析→行动 | 回顾项目问题并制定改进 |

## 快速开始

```bash
# 1. 进入 demo 目录
cd demo

# 2. 配置 API Key
cp .env.example .env
# 编辑 .env 填入 OPENAI_API_KEY

# 3. 安装依赖
pip install openai python-dotenv

# 4. 运行
python run_demo.py
```

## 自定义

你可以基于 `demo_crew.py` 中的三个核心类自由组合自己的多Agent协作方案：

```python
from demo_crew import Agent, Task, Crew

# 定义你的Agent
agent = Agent(role="...", goal="...", backstory="...")

# 定义任务
task = Task(description="...", expected_output="...", agent=agent)

# 组合并执行
crew = Crew(agents=[...], tasks=[...])
result = crew.kickoff("你的需求")
```

## 关于

本 Demo 是"软件开发项目流程梳理"项目的一部分。
设计目的：展示多Agent协作的工作原理，不依赖特定框架。
