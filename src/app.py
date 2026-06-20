import pandas as pd
import streamlit as st

from agent import DailyAgent
from config import settings
from evaluation import evaluate_demo_output
from llm_client import DeepSeekClient
from memory import MemoryStore
from tools import ToolBox
from tracing import TraceLogger


st.set_page_config(page_title=settings.app_name, layout="wide", page_icon="⏱️")

st.markdown(
    """
<style>
.main-title {font-size: 2.4rem; font-weight: 800; letter-spacing: -0.04em; margin-bottom: 0.2rem;}
.sub-title {color: #667085; font-size: 1.05rem; margin-bottom: 1.2rem;}
.hero-card {background: linear-gradient(135deg, #eef4ff 0%, #f8fbff 50%, #fff7ed 100%); padding: 1.4rem 1.6rem; border-radius: 1.2rem; border: 1px solid #e6edf7; margin-bottom: 1rem;}
.feature-card {background: #ffffff; padding: 1rem; border-radius: 1rem; border: 1px solid #edf0f5; box-shadow: 0 8px 22px rgba(15,23,42,0.04); height: 100%;}
.small-muted {color:#667085; font-size:0.92rem;}
.chat-output {background:#f8fafc; padding:1rem; border-radius:1rem; border:1px solid #e5e7eb;}
</style>
""",
    unsafe_allow_html=True,
)

memory = MemoryStore(settings.memory_path)
tools = ToolBox()
llm = DeepSeekClient()
tracer = TraceLogger(settings.log_path)
agent = DailyAgent(memory, tools, llm, tracer)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "你好，我是微冲刺恢复舱。告诉我你现在卡住的任务、截止时间或混乱状态，我会帮你整理成一个马上能启动的微冲刺。",
        }
    ]
if "last_state" not in st.session_state:
    st.session_state.last_state = None

with st.sidebar:
    st.subheader("微冲刺工具箱")
    st.caption("适合 DDL 临近、拖延、低能量、资料混乱、项目答辩前冲刺等场景。")
    if st.button("清空当前对话", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "content": "已清空。请重新描述你现在最卡住的一件事。"}
        ]
        st.session_state.last_state = None
        st.rerun()
    st.divider()
    st.write("**推荐输入**")
    st.caption("“明天要交实验报告，我现在资料很乱，不知道先做什么。”")
    st.caption("“项目答辩快到了，代码还没完全跑通，帮我安排今晚。”")
    st.caption("“我拖延了两天论文开题，想先启动 25 分钟。”")

st.markdown('<div class="main-title">微冲刺恢复舱 Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">把拖延、焦虑和混乱任务，压缩成 15-25 分钟可以立刻开始的行动。</div>', unsafe_allow_html=True)

st.markdown(
    """
<div class="hero-card">
  <b>它解决什么问题？</b><br>
  当你不是缺少长期规划，而是因为任务太乱、截止太近、状态太低而无法启动时，系统会帮你完成：场景判断、最小行动、风险兜底、今日交付物和复盘目标。
</div>
""",
    unsafe_allow_html=True,
)

# col_a, col_b, col_c = st.columns(3)
# with col_a:
#     st.markdown('<div class="feature-card"><b>更容易开始</b><br><span class="small-muted">把大任务拆成一个低阻力微动作。</span></div>', unsafe_allow_html=True)
# with col_b:
#     st.markdown('<div class="feature-card"><b>更适合真实 DDL</b><br><span class="small-muted">优先保住最小可交付物，而不是追求完美计划。</span></div>', unsafe_allow_html=True)
# with col_c:
#     st.markdown('<div class="feature-card"><b>可以连续追问</b><br><span class="small-muted">支持多轮对话，持续细化输出目标。</span></div>', unsafe_allow_html=True)

st.divider()

chat_col, plan_col = st.columns([1.25, 0.9])

with chat_col:
    st.subheader("对话工作台")
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("描述你现在卡住的任务，例如：明天要交报告，但我资料很乱...")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        conversation_context = "\n".join(
            f"{message['role']}: {message['content']}" for message in st.session_state.messages[-8:]
        )
        with st.chat_message("assistant"):
            with st.spinner("正在整理你的目标、压缩微冲刺并生成可执行输出..."):
                state = agent.run(conversation_context)
                st.session_state.last_state = state
                st.markdown(state.result)
        st.session_state.messages.append({"role": "assistant", "content": state.result})
        st.rerun()

with plan_col:
    st.subheader("目标输出")
    state = st.session_state.last_state
    if state:
        metrics = evaluate_demo_output(state.plan, state.result, state.risks)
        st.success(f"当前场景：{state.scene}")
        st.markdown("**本轮微冲刺清单**")
        for index, step in enumerate(state.plan, 1):
            st.write(f"{index}. {step}")
        st.markdown("**今日最小交付物**")
        st.info(state.micro_contract.get("first_action", "完成一个最小可检查产出"))
        st.markdown("**风险提醒**")
        for risk in state.risks[:3]:
            st.caption(f"- {risk}")
        m1, m2, m3 = st.columns(3)
        m1.metric("可执行", metrics["actionability"])
        m2.metric("完整", metrics["completeness"])
        m3.metric("稳健", metrics["robustness"])
    else:
        st.info("开始对话后，这里会自动整理本轮目标、行动清单和最小交付物。")

with st.expander("详细信息"):
    tab1, tab2, tab3 = st.tabs(["Agent 轨迹", "记忆与评估", "作业要素"])
    with tab1:
        state = st.session_state.last_state
        if state:
            for step in state.steps:
                st.markdown(f"**{step.name}**")
                st.caption(f"Thought：{step.thought}")
                st.caption(f"Action：{step.action}")
                st.caption(f"Observation：{step.observation}")
        else:
            st.caption("暂无轨迹。")
    with tab2:
        hist = memory.load()
        if hist.get("metrics"):
            st.dataframe(pd.DataFrame(hist["metrics"]), use_container_width=True)
        else:
            st.caption("暂无历史指标。")
    with tab3:
        st.markdown(
            """
- SDD：Product / Architecture / API / Evaluation Spec
- 工具调用：场景识别、微计划、风险检查、知识策略、微契约
- 记忆机制：对话、任务、指标持久化
- 多步骤推理：ReAct 执行轨迹
- 多智能体：Scene Analyst、Micro Planner、Recovery Critic、Memory Keeper
- 可观测性：Trace 日志与指标面板
- LLM：DeepSeek API，失败自动离线兜底
"""
        )
