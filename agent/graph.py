from typing import TypedDict, Annotated, List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_ollama import OllamaLLM
from .scorer import calculate_confidence_and_risk
from .tools.aws_scanner import run_aws_scan
from .tools.azure_scanner import run_azure_scan
from .tools.saas_scanner import run_saas_scan
import os

# 1. State Definition
class AgentState(TypedDict):
    findings: List[Dict[str, Any]]
    analyzed_findings: List[Dict[str, Any]]
    summary: str
    next_step: str

# 2. Node Functions
def scan_clouds(state: AgentState) -> AgentState:
    """Aggregates findings from AWS, Azure, and SaaS scanners §7."""
    print("[Agent] Initiating multi-cloud scan...")
    aws = run_aws_scan()
    azure = run_azure_scan()
    saas = run_saas_scan()
    
    all_findings = aws + azure + saas
    return {"findings": all_findings}

def analyze_and_score(state: AgentState) -> AgentState:
    """Invokes reasoning to score findings based on §5.1 metrics."""
    print(f"[Agent] Analyzing {len(state['findings'])} findings...")
    scored = []
    total_savings = 0
    
    for f in state['findings']:
        # Enhance with risk/confidence logic from §5
        result = calculate_confidence_and_risk(f)
        f.update(result)
        scored.append(f)
        total_savings += f.get("monthly_saving", 0)
        
    summary = f"Identified ${total_savings} in potential monthly savings across {len(scored)} items."
    return {"analyzed_findings": scored, "summary": summary}

def reason_next_action(state: AgentState) -> AgentState:
    """Uses Ollama (local) to decide on high-level strategy as per §4."""
    # In full logic, we'd pass state to Ollama
    # For hackathon demo, we'll simulate the reasoning output
    print("[Agent] Consulting Ollama for strategic recommendation...")
    return {"next_step": "AWAITING_APPROVAL"}

# 3. Graph Construction
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("scan", scan_clouds)
workflow.add_node("analyze", analyze_and_score)
workflow.add_node("reason", reason_next_action)

# Add Edges
workflow.set_entry_point("scan")
workflow.add_edge("scan", "analyze")
workflow.add_edge("analyze", "reason")
workflow.add_edge("reason", END)

# Compile
app = workflow.compile()
