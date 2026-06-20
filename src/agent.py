from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List

from memory import MemoryStore
from tools import ToolBox
from llm_client import DeepSeekClient
from tracing import TraceLogger


@dataclass
class AgentStep:
    name: str
    thought: str
    action: str
    observation: str


@dataclass
class AgentState:
    goal: str
    mode: str
    scene: str
    plan: List[str]
    risks: List[str]
    roles: Dict[str, str]
    result: str
    micro_contract: Dict[str, str]
    steps: List[AgentStep] = field(default_factory=list)
    provider: str = "offline"
    warning: str = ""


class DailyAgent:
    def __init__(self, memory: MemoryStore, tools: ToolBox, llm: DeepSeekClient, tracer: TraceLogger):
        self.memory = memory
        self.tools = tools
        self.llm = llm
        self.tracer = tracer

    def _strategy_router(self, goal: str, scene: str) -> str:
        if scene in {"学业冲刺", "项目推进", "低能量自救"}:
            return "micro_sprint_workflow"
        return "structured_navigation"

    def _offline_result(self, goal: str, scene: str, plan: List[str], risks: List[str], knowledge: Dict[str, str], micro_contract: Dict[str, str]) -> str:
        return (
            f"## 场景判断\n{scene}\n\n"
            f"## 目标\n{goal}\n\n"
            "## 微冲刺执行方案\n"
            + "\n".join(f"{index}. {step}" for index, step in enumerate(plan, 1))
            + "\n\n## 风险控制\n"
            + "\n".join(f"- {risk}" for risk in risks)
            + f"\n\n## 本地知识策略\n{knowledge['answer']}\n\n"
            + "## 微契约\n"
            + f"- 第一动作：{micro_contract['first_action']}\n"
            + f"- 复盘规则：{micro_contract['review_rule']}\n\n"
            "## 下一步\n现在不要继续扩展计划，直接启动第一轮 15-25 分钟微冲刺。"
        )

    def _llm_result(
        self,
        goal: str,
        mode: str,
        scene: str,
        plan: List[str],
        risks: List[str],
        knowledge: Dict[str, str],
        micro_contract: Dict[str, str],
    ) -> tuple[str, str, str]:
        system_prompt = """
你是“微冲刺恢复舱 Micro-Sprint Recovery Agent”，不是通用聊天机器人。
你的产品定位：帮助学生、开发者和知识工作者在截止压力、拖延、低能量、资料混乱时，把混乱目标转化为 15-25 分钟可执行微冲刺。
你需要支持多轮对话：如果用户在追问、补充条件或修改目标，要结合上文保持连续性，不要像第一次对话一样重复介绍系统。
请遵循 SDD + ReAct 思想：先判断场景，再解释工具依据，再给出行动方案、风险控制、微契约和复盘指标。
输出要求：中文 Markdown；具体、克制、可执行；不要泛泛而谈；不要编造外部事实；优先把答案组织成“目标输出”。
""".strip()
        user_prompt = f"""
用户输入：{goal}
场景分类：{scene}
策略模式：{mode}
初始计划：{json.dumps(plan, ensure_ascii=False)}
风险检查：{json.dumps(risks, ensure_ascii=False)}
知识策略：{json.dumps(knowledge, ensure_ascii=False)}
微契约：{json.dumps(micro_contract, ensure_ascii=False)}
请生成最终 Agent 输出，结构必须包含：
1. 当前目标输出：用一句话明确用户本轮真正要完成什么
2. 为什么这样规划：结合对话上下文解释
3. 15-25 分钟微冲刺清单
4. 风险与兜底方案
5. 今日最小可交付物
6. 下一轮你可以继续问我的问题
7. 复盘指标
""".strip()
        response = self.llm.chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ])
        if response.ok:
            return response.content, response.provider, ""
        fallback = self._offline_result(goal, scene, plan, risks, knowledge, micro_contract)
        return fallback, response.provider, response.error or "DeepSeek 调用失败，已使用离线规则模式。"

    def run(self, goal: str) -> AgentState:
        started_at = datetime.now().isoformat(timespec="seconds")
        self.tracer.emit("agent_start", {"goal": goal})
        self.memory.add_conversation("user", goal)

        context = self.tools.analyze_context(goal)
        scene = context["scene"]
        mode = self._strategy_router(goal, scene)
        self.tracer.emit("strategy_routed", {"mode": mode, "scene": scene})

        plan = self.tools.plan_steps(goal)
        risks = self.tools.risk_check(goal)
        knowledge = self.tools.search_knowledge(goal)
        micro_contract = self.tools.create_micro_contract(goal)
        roles = {
            "Scene Analyst": "识别任务场景、紧急度和能量风险",
            "Micro Planner": "把大目标压缩为 15-25 分钟微冲刺",
            "Recovery Critic": "检查拖延、焦虑、过度规划和截止风险",
            "Memory Keeper": "保存微契约、对话、指标和复盘线索",
        }

        steps = [
            AgentStep("Scene Analysis", "先判断用户处于哪类真实任务困境。", "analyze_context", json.dumps(context, ensure_ascii=False)),
            AgentStep("Micro Planning", "避免宏大计划，压缩成可立刻启动的小冲刺。", "plan_steps", "已生成微冲刺行动计划。"),
            AgentStep("Playbook Retrieval", "使用本地策略库补充场景化方法。", "search_knowledge", knowledge["answer"]),
            AgentStep("Risk Critique", "检查截止、低能量、资源和 API 兜底风险。", "risk_check", "；".join(risks)),
            AgentStep("Micro Contract", "写入一条可复盘的执行契约。", "create_micro_contract", json.dumps(micro_contract, ensure_ascii=False)),
        ]

        priority = "high" if context["urgency"] == "高" else "normal"
        self.memory.add_task(goal, status="in_progress", priority=priority)
        result, provider, warning = self._llm_result(goal, mode, scene, plan, risks, knowledge, micro_contract)
        self.memory.add_conversation("assistant", result)
        self.memory.add_metric({
            "goal": goal,
            "scene": scene,
            "mode": mode,
            "provider": provider,
            "priority": priority,
            "urgency": context["urgency"],
            "energy_risk": context["energy_risk"],
            "timestamp": started_at,
        })
        self.tracer.emit("agent_finish", {"goal": goal, "scene": scene, "mode": mode, "provider": provider, "warning": warning})

        return AgentState(
            goal=goal,
            mode=mode,
            scene=scene,
            plan=plan,
            risks=risks,
            roles=roles,
            result=result,
            micro_contract=micro_contract,
            steps=steps,
            provider=provider,
            warning=warning,
        )
