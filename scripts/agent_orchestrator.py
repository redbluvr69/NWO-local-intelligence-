
"""
Local Cognitive Architecture - Agent Orchestrator
LangGraph-based stateful cyclic workflows with self-correction.
"""
from typing import TypedDict, Annotated, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
import json

from scripts.config import CONFIG
from scripts.query_engine import QueryEngine
from scripts.llm_client import LLMClient

# ============== STATE DEFINITIONS ==============

class AnalystState(TypedDict):
    """Shared state across all agent nodes."""
    research_query: str
    topic_context: str
    retrieved_context: str
    draft_analysis: str
    critic_feedback: str
    iteration_count: int
    max_iterations: int
    agent_assignments: List[str]
    final_report: str
    confidence_score: float
    loopholes_found: List[str]
    patterns_identified: List[str]
    messages: Annotated[list, add_messages]

class CriticEvaluation(BaseModel):
    """Structured critique output."""
    is_sufficient: bool = Field(description="Analysis meets quality threshold")
    confidence: float = Field(description="Confidence score 0-1")
    gaps: List[str] = Field(description="Missing information or analysis gaps")
    contradictions: List[str] = Field(description="Logical contradictions found")
    loopholes: List[str] = Field(description="Structural loopholes identified")
    suggested_refinements: List[str] = Field(description="Specific improvements needed")
    feedback: str = Field(description="Overall assessment")

# ============== NODE FUNCTIONS ==============

class AgentNodes:
    """Collection of agent node functions for LangGraph."""

    def __init__(self):
        self.query_engine = QueryEngine()
        self.llm = LLMClient()

    def retrieval_node(self, state: AnalystState) -> Dict:
        """Retrieve data from GraphRAG and vector stores."""
        print(f"\n[AGENT] 🔍 Research Specialist retrieving context... (Iteration {state['iteration_count']})")

        query = state["research_query"]

        # Deep hybrid retrieval
        result = self.query_engine.query(query, mode="deep")

        context = f"""
        RETRIEVED CONTEXT:
        {result['analysis']}

        Sources: {', '.join(result['sources'])}
        Vector hits: {result['vector_hits']}
        Graph entities: {result['graph_entities']}
        """

        return {
            "retrieved_context": context,
            "iteration_count": state["iteration_count"] + 1,
            "messages": [("system", f"Retrieved context for: {query}")]
        }

    def drafting_node(self, state: AnalystState) -> Dict:
        """Draft analytical report from retrieved context."""
        print(f"[AGENT] 📝 Lead Analyst drafting report...")

        context = state["retrieved_context"]
        feedback = state.get("critic_feedback", "")
        query = state["research_query"]

        system_msg = """You are a senior intelligence analyst. Draft a comprehensive analytical report.
Requirements:
- Structure: Executive Summary -> Deep Analysis -> Evidence -> Conclusions -> Recommendations
- Identify ALL loopholes, vulnerabilities, and structural weaknesses
- Compare against historical patterns and competitor benchmarks
- Cite specific evidence from context
- Flag uncertainty levels for each claim
- Propose actionable counter-strategies"""

        feedback_section = f"\n\nPREVIOUS CRITIQUE (address these):\n{feedback}" if feedback and feedback != "None" else ""

        messages = [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": f"Query: {query}\n\nContext:\n{context}{feedback_section}\n\nDraft comprehensive analysis:"}
        ]

        draft = self.llm.chat(messages, temperature=0.2, max_tokens=8192)

        return {
            "draft_analysis": draft,
            "messages": [("assistant", f"Drafted analysis ({len(draft)} chars)")]
        }

    def critic_node(self, state: AnalystState) -> Dict:
        """Critique draft for gaps, contradictions, and loopholes."""
        print(f"[AGENT] 🔍 Critic evaluating draft...")

        draft = state["draft_analysis"]
        query = state["research_query"]

        messages = [
            {"role": "system", "content": "You are a senior critical review analyst. Ruthlessly evaluate the analysis for gaps, contradictions, and missed loopholes."},
            {"role": "user", "content": f"Original query: {query}\n\nAnalysis to critique:\n{draft}\n\nEvaluate thoroughly. Identify every weakness."}
        ]

        try:
            critique = self.llm.structured_output(messages, CriticEvaluation)
            critique_dict = critique.dict()
        except:
            # Fallback
            raw = self.llm.chat(messages, temperature=0.1)
            critique_dict = {
                "is_sufficient": "sufficient" in raw.lower() or "complete" in raw.lower(),
                "confidence": 0.7,
                "gaps": [],
                "contradictions": [],
                "loopholes": [],
                "suggested_refinements": [raw[:500]],
                "feedback": raw[:1000]
            }

        print(f"[AGENT] Critic confidence: {critique_dict['confidence']:.2f} | Sufficient: {critique_dict['is_sufficient']}")

        return {
            "critic_feedback": critique_dict["feedback"],
            "confidence_score": critique_dict["confidence"],
            "loopholes_found": critique_dict.get("loopholes", []),
            "messages": [("system", f"Critique: {critique_dict['feedback'][:200]}...")]
        }

    def loophole_hunter_node(self, state: AnalystState) -> Dict:
        """Specialized agent for finding structural loopholes."""
        print(f"[AGENT] 🎯 Vulnerability Assessor hunting loopholes...")

        draft = state["draft_analysis"]
        query = state["research_query"]

        loophole_query = f"Find all structural loopholes, single points of failure, and exploitable weaknesses related to: {query}"
        loophole_result = self.query_engine.find_loopholes(query)

        messages = [
            {"role": "system", "content": "You are a vulnerability assessment specialist. Find every exploitable weakness and structural flaw."},
            {"role": "user", "content": f"Context: {loophole_result['analysis']}\n\nCurrent draft: {draft}\n\nIdentify ALL loopholes and rate severity:"}
        ]

        loophole_analysis = self.llm.chat(messages, temperature=0.1, max_tokens=4096)

        return {
            "loopholes_found": state.get("loopholes_found", []) + [loophole_analysis],
            "messages": [("system", "Loophole analysis complete")]
        }

    def pattern_analyst_node(self, state: AnalystState) -> Dict:
        """Specialized agent for historical pattern tracing."""
        print(f"[AGENT] 📊 Historical Pattern Analyst tracing trends...")

        query = state["research_query"]

        pattern_query = f"Trace historical patterns, recurring trends, and cyclical behaviors related to: {query}"
        pattern_result = self.query_engine.query(pattern_query, mode="deep")

        messages = [
            {"role": "system", "content": "You are a historical pattern analyst. Identify recurring structures, cyclical behaviors, and predictive indicators."},
            {"role": "user", "content": f"Context: {pattern_result['analysis']}\n\nExtract historical patterns and their predictive value:"}
        ]

        pattern_analysis = self.llm.chat(messages, temperature=0.2, max_tokens=4096)

        return {
            "patterns_identified": state.get("patterns_identified", []) + [pattern_analysis],
            "messages": [("system", "Pattern analysis complete")]
        }

    def synthesis_node(self, state: AnalystState) -> Dict:
        """Final synthesis of all agent outputs into coherent report."""
        print(f"[AGENT] 🏁 Lead Strategist synthesizing final report...")

        draft = state["draft_analysis"]
        loopholes = state.get("loopholes_found", [])
        patterns = state.get("patterns_identified", [])

        synthesis_context = f"""
        CORE ANALYSIS:
        {draft}

        LOOPHOLE ANALYSIS:
        {' '.join(loopholes)}

        HISTORICAL PATTERNS:
        {' '.join(patterns)}
        """

        messages = [
            {"role": "system", "content": "You are the Lead Strategist. Synthesize all agent outputs into a single, actionable intelligence report."},
            {"role": "user", "content": f"Synthesize the following into a final intelligence report:\n\n{synthesis_context}\n\nFormat:\n1. EXECUTIVE SUMMARY\n2. KEY FINDINGS\n3. LOOPHOLES & VULNERABILITIES (rated by severity)\n4. HISTORICAL PATTERNS & PREDICTIONS\n5. STRATEGIC RECOMMENDATIONS\n6. CONFIDENCE ASSESSMENT\n7. UNCERTAINTY FLAGS"}
        ]

        final_report = self.llm.chat(messages, temperature=0.2, max_tokens=16384)

        return {
            "final_report": final_report,
            "messages": [("system", "Final report synthesized")]
        }

# ============== ROUTER LOGIC ==============

def routing_decision(state: AnalystState) -> str:
    """Determine next node based on critique and iteration count."""
    feedback = state.get("critic_feedback", "")
    iteration = state["iteration_count"]
    max_iter = state.get("max_iterations", CONFIG.agent.max_iterations)
    confidence = state.get("confidence_score", 0.0)

    # Termination conditions
    if iteration >= max_iter:
        print(f"\n[ROUTER] ⏹️ Max iterations ({max_iter}) reached. Terminating.")
        return "synthesis"

    if "sufficient" in feedback.lower() and confidence >= CONFIG.agent.confidence_threshold:
        print(f"\n[ROUTER] ✅ Quality threshold met (confidence: {confidence:.2f}). Terminating.")
        return "synthesis"

    if "sufficient" in feedback.lower() or "complete" in feedback.lower():
        print(f"\n[ROUTER] ✅ Sufficient quality detected. Moving to synthesis.")
        return "synthesis"

    print(f"\n[ROUTER] 🔄 Iteration {iteration}/{max_iter} - Routing back for refinement.")
    return "retriever"

# ============== GRAPH BUILDER ==============

def build_analyst_graph() -> StateGraph:
    """Build and compile the LangGraph state machine."""
    nodes = AgentNodes()

    # Initialize graph
    builder = StateGraph(AnalystState)

    # Add nodes
    builder.add_node("retriever", nodes.retrieval_node)
    builder.add_node("drafter", nodes.drafting_node)
    builder.add_node("critic", nodes.critic_node)
    builder.add_node("loophole_hunter", nodes.loophole_hunter_node)
    builder.add_node("pattern_analyst", nodes.pattern_analyst_node)
    builder.add_node("synthesis", nodes.synthesis_node)

    # Define edges
    builder.set_entry_point("retriever")

    # Main loop: retriever -> drafter -> critic -> [loop or synthesis]
    builder.add_edge("retriever", "drafter")
    builder.add_edge("drafter", "critic")

    # Conditional routing from critic
    builder.add_conditional_edges(
        "critic",
        routing_decision,
        {
            "retriever": "retriever",
            "synthesis": "synthesis"
        }
    )

    # Parallel specialist agents (run once before synthesis)
    builder.add_edge("loophole_hunter", "synthesis")
    builder.add_edge("pattern_analyst", "synthesis")

    # Synthesis is terminal
    builder.add_edge("synthesis", END)

    return builder.compile()

# ============== EXECUTION ==============

def run_intelligence_analysis(query: str, max_iterations: int = None) -> Dict[str, Any]:
    """Execute full intelligence analysis workflow."""
    graph = build_analyst_graph()

    initial_state: AnalystState = {
        "research_query": query,
        "topic_context": "",
        "retrieved_context": "",
        "draft_analysis": "",
        "critic_feedback": "",
        "iteration_count": 0,
        "max_iterations": max_iterations or CONFIG.agent.max_iterations,
        "agent_assignments": ["researcher", "analyst", "critic", "loophole_hunter", "pattern_analyst"],
        "final_report": "",
        "confidence_score": 0.0,
        "loopholes_found": [],
        "patterns_identified": [],
        "messages": []
    }

    print("=" * 60)
    print("🧠 LOCAL COGNITIVE ARCHITECTURE - Intelligence Analysis")
    print("=" * 60)
    print(f"Query: {query}")
    print(f"Max iterations: {initial_state['max_iterations']}")
    print("=" * 60)

    # Execute
    final_state = graph.invoke(initial_state)

    return {
        "query": query,
        "iterations": final_state["iteration_count"],
        "confidence": final_state.get("confidence_score", 0),
        "report": final_state.get("final_report", final_state.get("draft_analysis", "No report generated")),
        "loopholes": final_state.get("loopholes_found", []),
        "patterns": final_state.get("patterns_identified", []),
        "messages": final_state.get("messages", [])
    }
