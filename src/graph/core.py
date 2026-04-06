from langgraph.graph import StateGraph, START, END
from .utils.loader import setup_node
from .utils.base import WorkState

# Node definition
node_1 = setup_node('01_planner.yaml')
node_2 = setup_node('02_analyzer.yaml')
node_3 = setup_node('03_dev_1.yaml')
node_3_5 = setup_node('04_dev_1_5.yaml')
node_4 = setup_node('04_dev_2.yaml')
node_5 = setup_node('05_cto_review.yaml')
node_6 = setup_node('06_save.yaml')
node_b1 = setup_node('b01_feedback.yaml')
node_cancelled = 

# Forward Nodes
workgraph = StateGraph(WorkState)
workgraph.add_node("planner", node_1)
workgraph.add_node("analyzer", node_2)
workgraph.add_node("dev_1", node_3)
workgraph.add_node("dev_1_5", node_3_5)
workgraph.add_node("dev_2", node_4)
workgraph.add_node("cto_review", node_5)
workgraph.add_node("save", node_6)

# Backward Nodes
workgraph.add_node("feedback.planner", node_b1)

# Rejected-situation Nodes
workgraph.add_node("cancelled", node_cancelled)

# Graph routing
def route_after_analysis(state: WorkState):
    decision = state['analyzer_decision']
    if decision == "approved": return "dev_1"
    if decision == "rejected": return "feedback.planner"
    return "cancelled"

def route_after_cto(state: WorkState):
    decision = state["cto_review_decision"]
    if decision == "approved": return "save"
    if decision == "rejected": return "planner" # 1번(제안) 대신 기획단계로 복귀 (유연성)
    return "cancelled" # 거절 시 종료

# Forward Stream
workgraph.add_edge(START, "planner")
workgraph.add_edge("planner", "analyzer")
workgraph.add_conditional_edges(
    "analyzer", 
    route_after_analysis,
    {
        "feedback.planner": "feedback.planner", 
        "dev_1": "dev_1",
        "cancelled": END
    }
)
workgraph.add_edge("dev_1", "dev_1_5")
workgraph.add_edge("dev_1_5", "dev_2")
workgraph.add_edge("dev_2", "cto_review")
workgraph.add_conditional_edges(
    "cto_review", 
    route_after_cto,
    {
        "planner": "planner",
        "save": "save",
        "cancelled": END
    }
)
workgraph.add_edge("save", END)

# Backward Stream
workgraph.add_edge("feedback.planner", "planner")