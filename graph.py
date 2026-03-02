from typing import TypedDict
from langgraph.graph import StateGraph, END
from agents import run_proposer, run_critic, run_contradictor, run_evaluator


# ── Shared State ──────────────────────────────────────────────────────────────

class DebatingResearcherState(TypedDict):
    question: str
    rag_context: str
    proposal: str
    critique: str
    contradiction: str
    final_answer: str


# ── Nodes ─────────────────────────────────────────────────────────────────────

def proposer_node(state: DebatingResearcherState) -> DebatingResearcherState:
    print("  📝 Proposer is building the evidence-based answer...")
    proposal = run_proposer(state["question"], state["rag_context"])
    return {**state, "proposal": proposal}


def critic_node(state: DebatingResearcherState) -> DebatingResearcherState:
    print("  🔬 Critic is evaluating the proposal...")
    critique = run_critic(state["question"], state["proposal"])
    return {**state, "critique": critique}


def contradictor_node(state: DebatingResearcherState) -> DebatingResearcherState:
    print("  🔄 Contradictor is building the alternative interpretation...")
    contradiction = run_contradictor(state["question"], state["proposal"], state["critique"])
    return {**state, "contradiction": contradiction}


def evaluator_node(state: DebatingResearcherState) -> DebatingResearcherState:
    print("  ⚖️  Evaluator is synthesizing the final answer...")
    final = run_evaluator(
        state["question"],
        state["proposal"],
        state["critique"],
        state["contradiction"],
    )
    return {**state, "final_answer": final}


# ── Build Graph ───────────────────────────────────────────────────────────────

def build_debate_graph():
    graph = StateGraph(DebatingResearcherState)

    graph.add_node("proposer", proposer_node)
    graph.add_node("critic", critic_node)
    graph.add_node("contradictor", contradictor_node)
    graph.add_node("evaluator", evaluator_node)

    graph.set_entry_point("proposer")
    graph.add_edge("proposer", "critic")
    graph.add_edge("critic", "contradictor")
    graph.add_edge("contradictor", "evaluator")
    graph.add_edge("evaluator", END)

    return graph.compile()


def run_debate(question: str, rag_context: str) -> dict:
    """Run the full Debating Researcher pipeline and return all agent outputs."""
    compiled = build_debate_graph()

    initial_state = DebatingResearcherState(
        question=question,
        rag_context=rag_context,
        proposal="",
        critique="",
        contradiction="",
        final_answer="",
    )

    return compiled.invoke(initial_state)