# 微冲刺恢复舱 Agent

## 项目简介
一个面向 DDL 临近、拖延、低能量、资料混乱等真实困境的 AI Agent 系统，把混乱任务转化为 15-25 分钟可执行微冲刺，并通过多轮对话、记忆、Trace 和评估形成闭环。最终界面突出真实用途，默认隐藏复杂技术细节，后续可继续扩展。

## 方向
方向一：Agentic AI 原生开发

## 选题原因
多数 Agent 课程项目集中在通用聊天、学习助手、会议纪要或文档问答。本项目选择“低能量 + 截止压力 + 任务启动困难”这一小众但高频的真实场景。用户在 DDL 临近时往往不是完全不知道长期计划，而是无法开始第一个动作。本系统强调微冲刺、最小交付物和复盘闭环，避免生成空泛宏大计划。

## 技术栈
- AI IDE: Trae CN / Cursor
- LLM: DeepSeek API
- Agent 设计: ReAct 多步骤推理、轻量多智能体协作
- 协议思想: Function Calling 风格工具层
- 前端: Streamlit
- 记忆: 本地 JSON 长短期记忆
- 可观测: Trace JSONL 日志、指标面板
- 容器: Docker

## 核心功能
- 多轮对话：用户可以连续补充条件，系统持续调整目标输出
- 微冲刺规划：把混乱任务压缩成 15-25 分钟行动清单
- 场景识别：识别学业冲刺、项目推进、会议复盘、资料整理、低能量自救等场景
- 风险兜底：识别任务过大、时间不足、状态低、API 不可用等风险
- 微契约：生成 first_action 和 review_rule，便于复盘
- DeepSeek 真实调用：`.env` 配置 Key 后真实调用，失败自动离线兜底
- 答辩展示区：折叠展示 ReAct 轨迹、记忆、评估和作业要素

## 目录结构
- `src/app.py`: Streamlit 前端与多轮对话工作台
- `src/agent.py`: Agent 编排、状态管理、多步骤推理与多角色协作
- `src/llm_client.py`: DeepSeek Chat API 客户端
- `src/tools.py`: 场景识别、微计划、风险检查、微契约等工具
- `src/memory.py`: 对话、任务、指标记忆
- `src/tracing.py`: 可观测事件日志
- `src/evaluation.py`: Agent 输出评估
- `src/config.py`: `.env` 配置读取
- `docs/architecture.md`: 架构说明
- `docs/CS599_大作业报告.pdf`: 课程报告正文

## 环境搭建

### 1. 创建并激活虚拟环境

```powershell
cd E:\class\project
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

如果提示禁止脚本运行：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 2. 安装依赖

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. 配置 DeepSeek API

```powershell
copy .env.example .env
```

编辑 `.env`：

```env
DEEPSEEK_API_KEY=你的DeepSeek_API_KEY
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

### 4. 启动项目

```powershell
streamlit run src/app.py
```

打开：

```text
http://localhost:8501
```

## 项目状态
- [x] Proposal
- [x] MVP
- [ ] Final
