from __future__ import annotations

from datetime import datetime
from typing import Dict, List


class ToolBox:
    def analyze_context(self, text: str) -> Dict[str, str]:
        urgency_words = ["明天", "今晚", "马上", "尽快", "ddl", "截止", "考试", "答辩"]
        energy_words = ["累", "焦虑", "拖延", "没状态", "压力", "混乱", "来不及"]
        urgency = "高" if any(word in text.lower() for word in urgency_words) else "中"
        energy_risk = "高" if any(word in text for word in energy_words) else "中"
        return {
            "urgency": urgency,
            "energy_risk": energy_risk,
            "scene": self.classify_scene(text),
        }

    def classify_scene(self, text: str) -> str:
        scene_keywords = {
            "学业冲刺": ["考试", "复习", "课程", "作业", "论文", "报告", "答辩"],
            "项目推进": ["项目", "需求", "开发", "代码", "测试", "上线"],
            "会议复盘": ["会议", "纪要", "讨论", "待办", "同步"],
            "资料整理": ["资料", "文档", "笔记", "整理", "归档"],
            "低能量自救": ["焦虑", "拖延", "累", "混乱", "没状态", "压力"],
        }
        for scene, keywords in scene_keywords.items():
            if any(keyword in text for keyword in keywords):
                return scene
        return "通用任务导航"

    def plan_steps(self, goal: str) -> List[str]:
        context = self.analyze_context(goal)
        scene = context["scene"]
        if scene == "低能量自救":
            return ["把任务缩小到 15 分钟内可完成的最小动作", "清理一个外部干扰源", "完成第一轮低压力输出", "记录卡住点并请求外部帮助", "用 3 句话复盘下一步"]
        if scene == "学业冲刺":
            return ["列出必须提交或掌握的最小范围", "按截止时间排序并标记高分值任务", "安排 25 分钟专注块", "产出可检查的笔记/代码/报告片段", "用错题或清单复盘薄弱点"]
        if scene == "项目推进":
            return ["明确交付物和验收标准", "拆分需求、实现、测试、文档四类任务", "识别阻塞依赖和负责人", "完成最小可运行版本", "记录风险并安排下一轮迭代"]
        if scene == "会议复盘":
            return ["提取会议结论", "提取负责人和截止时间", "区分决策、问题和待办", "生成后续跟进清单", "设置下次检查点"]
        return ["明确目标的完成定义", "拆分为 3-5 个可执行动作", "标记优先级和依赖", "执行第一个最小动作", "复盘结果并调整计划"]

    def risk_check(self, goal: str) -> List[str]:
        context = self.analyze_context(goal)
        risks = ["目标可能过大，需要先定义最小完成版本", "时间估计可能偏乐观，需要预留缓冲", "如果 DeepSeek/API 不可用，系统需要离线兜底"]
        if context["energy_risk"] == "高":
            risks.append("用户当前可能处于低能量或焦虑状态，计划必须降低启动成本")
        if context["urgency"] == "高":
            risks.append("任务存在明显截止压力，需要优先处理高收益部分")
        return risks

    def search_knowledge(self, query: str) -> Dict[str, str]:
        scene = self.classify_scene(query)
        playbooks = {
            "学业冲刺": "采用 25 分钟专注块 + 输出导向复习：先做能交付的材料，再补知识漏洞。",
            "项目推进": "采用 MVP 优先原则：先跑通最小链路，再扩展功能与美化界面。",
            "会议复盘": "采用 DACI/负责人机制：每条待办都需要负责人、动作、截止时间和验收标准。",
            "资料整理": "采用 PARA 方法：按项目、领域、资源、归档组织资料，避免只堆文件。",
            "低能量自救": "采用低摩擦启动：不要追求完美计划，先完成一个 15 分钟动作来恢复掌控感。",
        }
        return {
            "query": query,
            "scene": scene,
            "answer": playbooks.get(scene, "先明确完成定义，再拆解行动、识别风险、设置复盘指标。"),
            "source": "local_agentic_playbook",
        }

    def create_micro_contract(self, goal: str) -> Dict[str, str]:
        return {
            "title": goal,
            "status": "in_progress",
            "first_action": "在 15-25 分钟内完成一个可检查的小产出",
            "review_rule": "完成后用三句话记录：做了什么、卡在哪里、下一步是什么",
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }

    def create_todo(self, title: str) -> Dict[str, str]:
        contract = self.create_micro_contract(title)
        return {"title": title, "status": contract["status"], "created_at": contract["created_at"]}

    def summarize_notes(self, notes: str) -> str:
        return f"摘要：{notes[:180]}"
