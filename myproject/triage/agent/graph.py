from langgraph.graph import StateGraph, END
from .state import TriageState
from .nodes import classifer, extractor, reviewer

workflow = StateGraph(TriageState)

workflow.add_node("classifier",classifer)
workflow.add_node("extractor",extractor)
workflow.add_node("reviewer",reviewer)

workflow.set_entry_point("classifier")
workflow.add_edge(start_key="classifier", end_key="extractor")
workflow.add_edge(start_key="extractor", end_key="reviewer")
workflow.add_edge(start_key="reviewer", end_key=END)

triage_agent = workflow.compile()