import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()


# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Debating Researcher",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap');

/* Base */
html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: #080C10;
    color: #C8D6E5;
}

.stApp {
    background: #080C10;
}

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #0D1117; }
::-webkit-scrollbar-thumb { background: #1F6FEB; border-radius: 2px; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0D1117 !important;
    border-right: 1px solid #1C2A3A;
}
[data-testid="stSidebar"] * { color: #C8D6E5 !important; }

/* Header */
.main-header {
    text-align: center;
    padding: 2.5rem 0 1rem 0;
    border-bottom: 1px solid #1C2A3A;
    margin-bottom: 2rem;
}
.main-header h1 {
    font-family: 'Space Mono', monospace;
    font-size: 2.2rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #E6EDF3;
    margin: 0;
}
.main-header h1 span {
    color: #1F6FEB;
}
.main-header p {
    font-size: 0.85rem;
    color: #6E7F8D;
    margin-top: 0.4rem;
    font-family: 'Space Mono', monospace;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

/* Agent Cards */
.agent-card {
    background: #0D1117;
    border: 1px solid #1C2A3A;
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s ease;
}
.agent-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 3px; height: 100%;
}
.agent-card.researcher::before  { background: #1F6FEB; }
.agent-card.advocate::before    { background: #F0883E; }
.agent-card.steelman::before    { background: #3FB950; }
.agent-card.judge::before       { background: #BC8CFF; }

.agent-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 0.6rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.agent-label.researcher { color: #1F6FEB; }
.agent-label.advocate   { color: #F0883E; }
.agent-label.steelman   { color: #3FB950; }
.agent-label.judge      { color: #BC8CFF; }

.agent-content {
    font-size: 0.92rem;
    line-height: 1.7;
    color: #C8D6E5;
    white-space: pre-wrap;
}

/* Final Answer */
.final-answer-card {
    background: linear-gradient(135deg, #0D1B2A 0%, #0D1117 100%);
    border: 1px solid #1F6FEB;
    border-radius: 8px;
    padding: 1.6rem 1.8rem;
    margin-top: 1rem;
    box-shadow: 0 0 30px rgba(31, 111, 235, 0.08);
}
.final-answer-card .agent-label { color: #1F6FEB; }
.final-answer-card .agent-content { color: #E6EDF3; font-size: 0.95rem; }

/* Status badge */
.status-badge {
    display: inline-block;
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 2px 8px;
    border-radius: 3px;
    background: #1C2A3A;
    color: #8B949E;
    margin-left: 0.5rem;
}
.status-badge.active {
    background: rgba(31, 111, 235, 0.15);
    color: #1F6FEB;
}

/* Input area */
.stTextInput input, .stTextArea textarea {
    background: #0D1117 !important;
    border: 1px solid #1C2A3A !important;
    border-radius: 6px !important;
    color: #E6EDF3 !important;
    font-family: 'Syne', sans-serif !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #1F6FEB !important;
    box-shadow: 0 0 0 2px rgba(31,111,235,0.15) !important;
}

/* Buttons */
.stButton button {
    background: #1F6FEB !important;
    color: white !important;
    border: none !important;
    border-radius: 6px !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.2s ease !important;
}
.stButton button:hover {
    background: #388BFD !important;
    transform: translateY(-1px) !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #0D1117;
    border: 1px dashed #1C2A3A;
    border-radius: 8px;
    padding: 1rem;
}

/* Chat history */
.chat-question {
    background: #161B22;
    border: 1px solid #1C2A3A;
    border-radius: 6px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.9rem;
}
.chat-question .q-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    color: #6E7F8D;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 0.3rem;
}

/* Divider */
.section-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, #1C2A3A, transparent);
    margin: 1.5rem 0;
}

/* Thinking indicator */
.thinking-row {
    display: flex;
    gap: 0.8rem;
    margin-bottom: 0.8rem;
}
.thinking-step {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    padding: 4px 10px;
    border-radius: 3px;
    letter-spacing: 0.05em;
}
.thinking-step.done { background: rgba(63,185,80,0.1); color: #3FB950; }
.thinking-step.pending { background: #0D1117; color: #6E7F8D; border: 1px solid #1C2A3A; }
.thinking-step.active { background: rgba(31,111,235,0.1); color: #1F6FEB; border: 1px solid #1F6FEB; }

/* Sidebar items */
.sidebar-stat {
    background: #161B22;
    border: 1px solid #1C2A3A;
    border-radius: 6px;
    padding: 0.7rem 1rem;
    margin-bottom: 0.5rem;
}
.sidebar-stat .stat-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.6rem;
    color: #6E7F8D;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.sidebar-stat .stat-value {
    font-size: 1.1rem;
    font-weight: 700;
    color: #E6EDF3;
    margin-top: 2px;
}

/* Selectbox */
.stSelectbox > div > div {
    background: #0D1117 !important;
    border: 1px solid #1C2A3A !important;
    color: #E6EDF3 !important;
}
</style>
""", unsafe_allow_html=True)


# ── Session State Init ────────────────────────────────────────────────────────
if "rag" not in st.session_state:
    st.session_state.rag = None
if "ingested" not in st.session_state:
    st.session_state.ingested = False
if "history" not in st.session_state:
    st.session_state.history = []
if "query_count" not in st.session_state:
    st.session_state.query_count = 0
if "show_debate" not in st.session_state:
    st.session_state.show_debate = True


# ── Lazy imports (so streamlit loads fast) ────────────────────────────────────
@st.cache_resource
def get_rag_instance():
    from rag import build_rag
    return build_rag(working_dir="./rag_storage")


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    # Document upload
    st.markdown("""
    <div style='font-family: Space Mono, monospace; font-size: 0.7rem; 
                letter-spacing: 0.15em; text-transform: uppercase; 
                color: #6E7F8D; margin-bottom: 0.8rem;'>
        📁 Knowledge Base
    </div>
    """, unsafe_allow_html=True)

    uploaded_files = st.file_uploader(
        "Upload Documents (.txt, .pdf)",
        type=["txt", "pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    if uploaded_files:
        os.makedirs("./documents", exist_ok=True)
        for f in uploaded_files:
            with open(f"./documents/{f.name}", "wb") as out:
                out.write(f.getbuffer())

        if st.button("⚡ Build Knowledge Graph"):
            if not os.environ.get("CEREBRAS_API_KEY"):
                st.error("Enter your Cerebras API key first.")
            else:
                with st.spinner("Building knowledge graph..."):
                    try:
                        rag = get_rag_instance()
                        from rag import ingest_documents
                        ingest_documents(rag, docs_folder="./documents")
                        st.session_state.rag = rag
                        st.session_state.ingested = True
                        st.success(f"Ingested {len(uploaded_files)} file(s)!")
                    except Exception as e:
                        st.error(f"Error: {e}")

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    # Settings
    st.markdown("""
    <div style='font-family: Space Mono, monospace; font-size: 0.7rem; 
                letter-spacing: 0.15em; text-transform: uppercase; 
                color: #6E7F8D; margin-bottom: 0.8rem;'>
        🎛 Display
    </div>
    """, unsafe_allow_html=True)

    st.session_state.show_debate = st.toggle(
        "Show full debate", 
        value=st.session_state.show_debate
    )

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    # Stats
    st.markdown(f"""
    <div class='sidebar-stat'>
        <div class='stat-label'>Queries Run</div>
        <div class='stat-value'>{st.session_state.query_count}</div>
    </div>
    <div class='sidebar-stat'>
        <div class='stat-label'>Knowledge Base</div>
        <div class='stat-value' style='font-size:0.85rem;'>
            {'✅ Ready' if st.session_state.ingested else '⏳ Not Built'}
        </div>
    </div>
    <div class='sidebar-stat'>
        <div class='stat-label'>Model</div>
        <div class='stat-value' style='font-size:0.7rem; font-family: Space Mono, monospace;'>
            gpt-oss-120b
        </div>
    </div>
    """, unsafe_allow_html=True)


# ── Main Area ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class='main-header'>
    <h1>DEBATING<span>.</span>RESEARCHER</h1>
    <p>Deep Research · Internal Debate · LightRAG · Groq · LangGraph</p>
</div>
""", unsafe_allow_html=True)


# ── Question Input ────────────────────────────────────────────────────────────
col1, col2 = st.columns([5, 1])
with col1:
    question = st.text_input(
        "question",
        placeholder="Ask anything about your documents...",
        label_visibility="collapsed"
    )
with col2:
    run_btn = st.button("▶ Run", use_container_width=True)


# ── Run Debate ────────────────────────────────────────────────────────────────
def render_agent_card(agent_type: str, icon: str, label: str, content: str):
    st.markdown(f"""
    <div class='agent-card {agent_type}'>
        <div class='agent-label {agent_type}'>{icon} {label}</div>
        <div class='agent-content'>{content}</div>
    </div>
    """, unsafe_allow_html=True)


if run_btn and question:
    if not os.environ.get("CEREBRAS_API_KEY"):
        st.error("Please set your Cerebras API key in the .env file.")
    elif not st.session_state.ingested:
        st.warning("Please upload documents and build the knowledge graph first.")
    else:
        st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

        # Progress indicators
        progress_placeholder = st.empty()

        def show_progress(step: int):
            steps = ["RAG Query", "Proposer", "Critic", "Contradictor", "Evaluator"]
            html = "<div class='thinking-row'>"
            for i, s in enumerate(steps):
                if i < step:
                    cls = "done"
                    icon = "✓"
                elif i == step:
                    cls = "active"
                    icon = "●"
                else:
                    cls = "pending"
                    icon = "○"
                html += f"<div class='thinking-step {cls}'>{icon} {s}</div>"
            html += "</div>"
            progress_placeholder.markdown(html, unsafe_allow_html=True)

        try:
            from rag import query_rag
            from graph import run_debate

            rag = st.session_state.rag or get_rag_instance()

            # Step 0: RAG
            show_progress(0)
            rag_context = query_rag(rag, question)

            # Steps 1-4: Agents via LangGraph
            # We run agents step by step with progress updates
            from agents import run_proposer, run_critic, run_contradictor, run_evaluator

            show_progress(1)
            proposal = run_proposer(question, rag_context)

            show_progress(2)
            critique = run_critic(question, proposal)

            show_progress(3)
            contradiction = run_contradictor(question, proposal, critique)

            show_progress(4)
            final = run_evaluator(question, proposal, critique, contradiction)

            progress_placeholder.empty()

            # Store in history
            st.session_state.history.append({
                "question": question,
                "proposal": proposal,
                "critique": critique,
                "contradiction": contradiction,
                "final": final,
            })
            st.session_state.query_count += 1

            # Render results
            st.markdown(f"""
            <div class='chat-question'>
                <div class='q-label'>Your Question</div>
                {question}
            </div>
            """, unsafe_allow_html=True)

            if st.session_state.show_debate:
                render_agent_card("researcher", "📝", "Proposer · Evidence Builder", proposal)
                render_agent_card("advocate", "🔬", "Critic · Flaw Finder", critique)
                render_agent_card("steelman", "🔄", "Contradictor · Alternative Interpretation", contradiction)

            # Final answer always shown
            st.markdown(f"""
            <div class='final-answer-card'>
                <div class='agent-label judge'>⚖️ EVALUATOR · FINAL SYNTHESIZED ANSWER</div>
                <div class='agent-content'>{final}</div>
            </div>
            """, unsafe_allow_html=True)

        except Exception as e:
            progress_placeholder.empty()
            st.error(f"Error running debate: {e}")
            st.exception(e)


# ── History ───────────────────────────────────────────────────────────────────
if st.session_state.history and not run_btn:
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    st.markdown("""
    <div style='font-family: Space Mono, monospace; font-size: 0.7rem; 
                letter-spacing: 0.15em; text-transform: uppercase; 
                color: #6E7F8D; margin-bottom: 1rem;'>
        📜 Previous Queries
    </div>
    """, unsafe_allow_html=True)

    for i, item in enumerate(reversed(st.session_state.history[-5:])):
        with st.expander(f"Q: {item['question'][:80]}{'...' if len(item['question']) > 80 else ''}"):
            if st.session_state.show_debate:
                render_agent_card("researcher", "📝", "Proposer", item["proposal"])
                render_agent_card("advocate", "🔬", "Critic", item["critique"])
                render_agent_card("steelman", "🔄", "Contradictor", item["contradiction"])
            st.markdown(f"""
            <div class='final-answer-card'>
                <div class='agent-label judge'>⚖️ EVALUATOR · FINAL ANSWER</div>
                <div class='agent-content'>{item['final']}</div>
            </div>
            """, unsafe_allow_html=True)


# ── Empty state ───────────────────────────────────────────────────────────────
if not st.session_state.history and not run_btn:
    st.markdown("""
    <div style='text-align: center; padding: 4rem 0; color: #2C3E50;'>
        <div style='font-size: 3rem; margin-bottom: 1rem;'>⚖️</div>
        <div style='font-family: Space Mono, monospace; font-size: 0.8rem; 
                    letter-spacing: 0.15em; text-transform: uppercase;'>
            Upload documents → Build graph → Ask questions
        </div>
    </div>
    """, unsafe_allow_html=True)