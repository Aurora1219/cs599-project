# 数字生活交接 Agent 架构说明

## 1. 项目定位
本项目不是通用聊天机器人，也不是常见学习助手或会议纪要工具，而是面向“数字生活交接”的小众高价值场景。系统帮助用户在毕业、离职、家庭应急、设备更换、搬家或长期资料整理时，安全地梳理数字资产、重要文件、云盘资料、代码仓库、保险证件和紧急联系人。

核心原则：系统不保存秘密本身，而是帮助用户建立安全、分级、可更新、可撤销的访问路径。

## 2. 总体架构

```text
用户输入交接目标
  │
  ▼
Streamlit 数字生活交接工作台
  │
  ▼
DailyAgent 编排层
  ├── Strategy Router：判断 guided_inventory / secure_deep_workflow
  ├── Spec Analyst：将目标转化为规格、边界和成功指标
  ├── Asset Mapper：资产分级和敏感度判断
  ├── Privacy Guardian：隐私风险检查
  ├── Handover Planner：生成交接计划和交接卡
  └── Evaluator：记录 Trace、记忆和评估指标
  │
  ├── ToolBox 工具层
  │     ├── classify_asset
  │     ├── generate_handover_plan
  │     ├── privacy_risk_check
  │     ├── build_legacy_card
  │     └── create_todo
  │
  ├── DeepSeekClient LLM 层
  │     └── /chat/completions
  │
  ├── MemoryStore 记忆层
  │     └── data/memory.json
  │
  └── TraceLogger 可观测层
        └── data/traces.jsonl
```

## 3. 创新点
1. **小众但真实的需求场景**：数字生活交接不是高频娱乐需求，但在毕业、离职、家庭应急、遗产规划、个人知识管理中具有真实价值。
2. **隐私优先 Agent**：系统主动拒绝保存明文密码、验证码、完整证件号、银行卡号和私钥。
3. **资产分级与交接卡**：不是简单回答，而是输出资产画像、交接卡、授权原则和更新周期。
4. **SDD 到代码映射**：Product Spec、Architecture Spec、API Spec、Safety Spec、Evaluation Spec 都体现在模块中。
5. **ReAct 可解释轨迹**：前端展示 Thought、Action、Observation，方便课堂答辩说明 Agent 的推理过程。
6. **轻量多智能体协作**：Spec Analyst、Asset Mapper、Privacy Guardian、Handover Planner、Evaluator 分工协作。
7. **真实 DeepSeek 接入与离线兜底**：配置 API Key 后调用真实模型，失败时仍可稳定演示。

## 4. 作业技术要素覆盖
- SDD 规格驱动开发：README、architecture.md、specs.py。
- 工具使用 / Function Calling：tools.py 中的工具函数。
- 记忆机制：memory.py 保存对话、任务、指标。
- 状态管理与多步骤推理：agent.py 中的 AgentState 和 ReAct steps。
- 多智能体协作：前端展示多个专业角色。
- 可观测性与评估：tracing.py 与 evaluation.py。
- LLM：llm_client.py 真实调用 DeepSeek API。
- Docker：Dockerfile。
