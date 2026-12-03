
from langgraph.graph import StateGraph, START, END
from analyzer import analyze
from scorer import score_after, score_before
from rewriter import rewrite
from researcher import research
from outreach import generate_outreach
from state import AgentState


phase1_graph = StateGraph(AgentState)

phase1_graph.add_node("analyze", analyze)
phase1_graph.add_node("score_before", score_before)
phase1_graph.add_node("score_after", score_after)
phase1_graph.add_node("rewrite", rewrite)

phase1_graph.add_edge(START, "analyze")
phase1_graph.add_edge("analyze", "score_before")
phase1_graph.add_edge("score_before", "rewrite")
phase1_graph.add_edge("rewrite", "score_after")
phase1_graph.add_edge("score_after", END)

phase1_app = phase1_graph.compile()

phase2_graph = StateGraph(AgentState)

phase2_graph.add_node("research", research)
phase2_graph.add_node("generate_outreach", generate_outreach)

phase2_graph.add_edge(START, "research")
phase2_graph.add_edge("research", "generate_outreach")
phase2_graph.add_edge("generate_outreach", END)

phase2_app = phase2_graph.compile()


