"""
app.py
Interactive AI Control Plane & Multi-Agent Orchestrator UI for seam-3plus1.
Run with: streamlit run app.py
"""
from __future__ import annotations
import plotly.graph_objects as go
import streamlit as st

from seam_3plus1 import (
    AgentSwarmRouter,
    OpenAICompatibleAdapter,
)

st.set_page_config(
    page_title="SEAM 3+1 | Adaptive Multi-Agent Control Plane",
    page_icon="🔺",
    layout="wide",
)

def _init_router(profile: str, step_gain: float) -> AgentSwarmRouter:
    router = AgentSwarmRouter(profile=profile, z_cutoff=1.8, step_gain=step_gain)
    router.register_agent("exec_1", pillar="E", label="Executor (E)")
    router.register_agent("ver_1", pillar="B", label="Verifier (B)")
    router.register_agent("exp_1", pillar="C", label="Explorer (C)")
    # Initial healthy H1 feedback loop
    router.record_interaction("exec_1", "ver_1", "TRANSFORMS", 0.92)
    router.record_interaction("ver_1", "exp_1", "AMPLIFIES", 0.94)
    router.record_interaction("exp_1", "exec_1", "CONTAINS", 0.93)
    return router

def _build_simplex_figure(router: AgentSwarmRouter) -> go.Figure:
    """Renders the conserved E/B/C barycentric ternary simplex and live trajectory."""
    fig = go.Figure()

    # Parity equilibrium target (0.3333, 0.3333, 0.3333)
    fig.add_trace(
        go.Scatterternary(
            a=[0.3333],
            b=[0.3333],
            c=[0.3333],
            mode="markers+text",
            name="Parity (0.3333)",
            text=["Parity"],
            textposition="bottom center",
            marker=dict(symbol="star", size=14, color="#22c55e", line=dict(width=1, color="black")),
        )
    )

    if router.history:
        e_hist = [t.weights["E"] for t in router.history]
        b_hist = [t.weights["B"] for t in router.history]
        c_hist = [t.weights["C"] for t in router.history]
        labels = [f"Turn {t.turn} ({t.governance_mode})" for t in router.history]

        # Trajectory path
        fig.add_trace(
            go.Scatterternary(
                a=e_hist,
                b=b_hist,
                c=c_hist,
                mode="lines+markers",
                name="Trajectory",
                text=labels,
                line=dict(color="#6366f1", width=2),
                marker=dict(size=8, color="#6366f1"),
            )
        )

        # Highlight latest state
        fig.add_trace(
            go.Scatterternary(
                a=[e_hist[-1]],
                b=[b_hist[-1]],
                c=[c_hist[-1]],
                mode="markers",
                name="Current State",
                marker=dict(
                    size=13,
                    color="#ef4444" if router.kernel.state.in_shock else "#3b82f6",
                    line=dict(width=2, color="white"),
                ),
            )
        )

    fig.update_layout(
        title="Conserved 3+1 Barycentric Simplex (O = 0.0001 Seam)",
        ternary=dict(
            sum=0.9999,
            aaxis=dict(title="Efficiency (E)", min=0.15, linewidth=2),
            baxis=dict(title="Balance (B)", min=0.15, linewidth=2),
            caxis=dict(title="Change (C)", min=0.15, linewidth=2),
        ),
        height=420,
        margin=dict(l=40, r=40, t=50, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
    )
    return fig

# --- Sidebar Controls ---
with st.sidebar:
    st.title("🔺 SEAM 3+1 Control Plane")
    st.caption("Conserved Simplex + Fibonacci Sieve + Z2 Homology")

    profile = st.selectbox("Kernel Tolerance Profile", ["STANDARD", "TIGHT", "WIDE"], index=0)
    step_gain = st.slider("Topological Step Gain", min_value=0.01, max_value=0.10, value=0.06, step=0.01)

    st.divider()
    backend_mode = st.radio("Execution Backend", ["Offline Simulator", "Ollama / OpenAI API"])

    if backend_mode == "Ollama / OpenAI API":
        base_url = st.text_input("Base URL", value="http://localhost:11434/v1")
        model_name = st.text_input("Model Name", value="llama3.2")
        api_key = st.text_input("API Key", value="ollama", type="password")
    else:
        base_url, model_name, api_key = "", "", ""

    st.divider()
    st.markdown("**Topology Controls**")
    c1, c2 = st.columns(2)
    with c1:
        inject_void = st.button("Inject H2 Void", use_container_width=True, help="Creates an ungrounded echo-chamber shell")
    with c2:
        heal_void = st.button("Heal w/ Hub", use_container_width=True, help="Adds a central Balance ('B') verifier hub")

    if st.button("Reset Kernel", use_container_width=True):
        st.session_state.router = _init_router(profile, step_gain)
        st.rerun()

if "router" not in st.session_state:
    st.session_state.router = _init_router(profile, step_gain)

router: AgentSwarmRouter = st.session_state.router

# Handle H2 Echo-Chamber Void Injection
if inject_void:
    router.clear_interactions()
    for i in range(6):
        p = "E" if i % 2 == 0 else "C"
        router.register_agent(f"echo_{i}", pillar=p, label=f"EchoAgent_{i}")
    antipodal = {(0, 1), (1, 0), (2, 3), (3, 2), (4, 5), (5, 4)}
    for i in range(6):
        for j in range(i + 1, 6):
            if (i, j) not in antipodal:
                router.record_interaction(f"echo_{i}", f"echo_{j}", "AMPLIFIES", 0.90)
    router.step_cycle(stream_items=["echo_probe_1", "echo_probe_2", "echo_probe_3"])

# Handle Cavity Healing via Balance ('B') Verifier Hub
if heal_void:
    router.register_agent("verifier_hub", pillar="B", label="BalanceGrounder")
    for i in range(6):
        if f"echo_{i}" in router.agents:
            router.record_interaction("verifier_hub", f"echo_{i}", "CONTAINS", 0.90)
            router.record_interaction(f"echo_{i}", "verifier_hub", "CONTAINS", 0.90)
    router.step_cycle(stream_items=["grounding_probe_1", "grounding_probe_2", "grounding_probe_3"])

# --- Main Header & Live 3+1 Telemetry ---
st.header("Adaptive Multi-Agent AI Orchestrator")

w = router.kernel.state.weights_dict
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Efficiency (E)", f"{w['E']:.4f}", delta=f"{w['E'] - 0.3333:+.4f}")
m2.metric("Balance (B)", f"{w['B']:.4f}", delta=f"{w['B'] - 0.3333:+.4f}")
m3.metric("Change (C)", f"{w['C']:.4f}", delta=f"{w['C'] - 0.3333:+.4f}")
m4.metric("Observer Seam (O)", f"{w['O']:.4f}", help="Immutable 0.0001 conservation anchor")
m5.metric("Seam Shear", f"{router.kernel.state.seam_shear:.5f}")

# --- Two-Column Workspace: Prompt Router + Live Simplex Plot ---
left_col, right_col = st.columns([1.3, 1.0])

with left_col:
    st.subheader("Route Prompt or Context Chunks")
    user_input = st.text_area(
        "Enter lines or sentences (partitioned via exact Fibonacci golden-ratio phase):",
        value=(
            "Analyze the trade-offs of deploying autonomous agents in production.\n"
            "Verify what guardrails prevent runaway feedback loops and hallucinated consensus.\n"
            "Propose a novel architecture for balancing exploration with strict verification."
        ),
        height=130,
    )
    weighted_routing = st.checkbox("Weight golden-ratio routing by live E / B / C simplex", value=True)

    if st.button("Run Orchestration Turn", type="primary"):
        chunks = [line.strip() for line in user_input.splitlines() if line.strip()]
        if not chunks:
            st.warning("Enter at least one line or sentence to route.")
        else:
            if backend_mode == "Ollama / OpenAI API":
                adapter = OpenAICompatibleAdapter(
                    model=model_name,
                    base_url=base_url,
                    api_key=api_key,
                )
                adapter.bind_all(router)

            with st.spinner("Partitioning stream via Fibonacci sieve & scanning Z2 topology..."):
                tel = router.step_cycle(stream_items=chunks, weighted_routing=weighted_routing)

            if tel.void_alert:
                st.error(f"Topological Alert ({tel.void_alert['type']}): {tel.void_alert['signature']}")
            else:
                st.success(f"Turn {tel.turn} Complete | Mode: {tel.governance_mode} | Betti: {tel.betti}")

with right_col:
    st.plotly_chart(_build_simplex_figure(router), use_container_width=True)

# --- Latest Worker Outputs ---
if router.history:
    latest = router.history[-1]
    st.divider()
    st.subheader(f"Turn {latest.turn} Agent Outputs")
    c_e, c_b, c_c = st.columns(3)
    for col, pillar, title in [
        (c_e, "E", "⚡ Executor (E)"),
        (c_b, "B", "⚖️ Verifier (B)"),
        (c_c, "C", "🔭 Explorer (C)"),
    ]:
        out = latest.worker_outputs[pillar]
        with col:
            st.markdown(f"#### {title}")
            st.caption(f"Routed Chunks: {out['processed_items']} | Weight: {out['allocated_weight']:.4f}")
            if out.get("response"):
                st.write(out["response"])
            else:
                st.json(out)

    # --- Turn History Table ---
    st.divider()
    st.subheader("Telemetry & Simplex Trajectory History")
    rows = [
        {
            "Turn": t.turn,
            "Mode": t.governance_mode,
            "Betti [B0, B1, B2]": str(t.betti),
            "Routed (E/B/C)": f"{t.routed_counts['E']}/{t.routed_counts['B']}/{t.routed_counts['C']}",
            "E": t.weights["E"],
            "B": t.weights["B"],
            "C": t.weights["C"],
            "Shear": t.seam_shear,
        }
        for t in router.history
    ]
    st.dataframe(rows, use_container_width=True)

