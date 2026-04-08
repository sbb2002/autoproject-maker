from pathlib import Path
from langgraph.graph import StateGraph, START, END

from entities import WorkStateEntity as WSE
from infra import (
    setup_qtln_node,
    setup_decision_node,
    setup_export_node,
    setup_feedback_node,
    setup_cancel_node
)


# Node definition
def ready_for_qtln_nodes():
    """roles 폴더 내 모든 yaml 파일의 설정을 불러와 dict 형태로 노드들을 반환하는 메서드."""
    ROOT_DIR = Path(__file__).parents[3]
    ROLES_DIR = ROOT_DIR / "roles"
    
    yaml_files = ROLES_DIR.glob("*.yaml")
    dict_nodes = {}
    for yaml_file in yaml_files:
        node = setup_qtln_node(yaml_file.name)
        dict_nodes[node.role] = node
        
    return dict_nodes

def ready_for_feedback_nodes(node_names: list):
    dict_nodes = {}
    for node_name in node_names:
        dict_nodes[node_name] = setup_feedback_node(
            comment_target=node_name, human=True)
        
    return dict_nodes

nodes_qtln = ready_for_qtln_nodes()
nodes_feedback = ready_for_feedback_nodes(node_names=nodes_qtln.keys())

node_decision = setup_decision_node()
node_export = setup_export_node(exported_dirname="default_project")
node_cancel = setup_cancel_node(cancelled_dirname="default_project")

# Workgraph Initialization
workgraph = StateGraph(WSE)

# Add nodes
for role, node in nodes_qtln.items():
    workgraph.add_node(role, node)
for role, node in nodes_feedback.items():
    workgraph.add_node(f"feedback.{role}", node)
workgraph.add_node("decision", node_decision)
workgraph.add_node("export", node_export)
workgraph.add_node("cancel", node_cancel)

# Route definition
class NodeRouter:
    def __init__(
            self, 
            node_current: str,
            node_approved: str,
            node_revised: str
            ):
        
        self.node_current = node_current
        self.node_approved = node_approved
        self.node_revised = node_revised

    def __call__(self, state: WSE):
        return self.route(state)

    def route(self, state: WSE):
        decision = state[self.node_current]
        if decision == "approved": return self.node_approved
        if decision == "revised": return f"feedback.{self.node_revised}"
        return "cancelled"
    
# Edges drawing
workgraph.add_edge(START, "planner")
workgraph.add_edge("planner", "decision.planner")
workgraph.add_conditional_edges(
    "decision.planner",
    NodeRouter("decision.planner", "analyzer", "planner")
)
workgraph.add_edge("analyzer", "decision.analyzer")
workgraph.add_conditional_edges(
    "decision.analyzer",
    NodeRouter("decision.analyzer", "dev1", "analyzer")
)
workgraph.add_edge("dev1", "dev2")
workgraph.add_edge("dev2", "dev3")
workgraph.add_edge("dev3", "summary")
workgraph.add_conditional_edges(
    "decision.summary",
    NodeRouter("decision.summary", "planner", )
)




##### Below will deprecated soon. #####
def setup_base_nodes():
    ROOT_DIR = Path(__file__).parents[3]
    ROLES_DIR = ROOT_DIR / "roles"

    dict_seq_nodes = {}
    dict_nodes_names = {}
    yaml_files = ROLES_DIR.glob("*.yaml")
    yaml_files = sorted(yaml_files)  # Ensure consistent order
    
    # Role-based Nodes
    for n, yaml_file in enumerate(yaml_files):
        dict_seq_nodes[n] = setup_node(yaml_file.name)
        dict_nodes_names[n] = yaml_file.stem

    # Functional Nodes
    dict_seq_nodes['back'] = setup_node('b01_feedback.yaml')
    dict_seq_nodes['save'] = setup_simple_node('save')
    dict_seq_nodes['cancel'] = setup_simple_node('cancel')
    dict_nodes_names['back'] = 'feedback.planner'
    dict_nodes_names['save'] = 'save'
    dict_nodes_names['cancel'] = 'cancelled'

    return dict_seq_nodes, dict_nodes_names

def setup_feedback_nodes():
    ROOT_DIR = Path(__file__).parents[3]
    ROLES_DIR = ROOT_DIR / "roles" / "feedback"

    dict_seq_nodes = {}
    dict_nodes_names = {}
    yaml_files = ROLES_DIR.glob("*.yaml")
    yaml_files = sorted(yaml_files)  # Ensure consistent order
    
    for n, yaml_file in enumerate(yaml_files):
        dict_seq_nodes[n] = setup_node(yaml_file.name)
        dict_nodes_names[n] = yaml_file.stem

    return dict_seq_nodes, dict_nodes_names

def setup_all_nodes():
    # Base Nodes
    # Feedback Nodes
    # Functional Nodes
    ...

# Graph Initialization
nodes, node_names = setup_all_nodes()

# Roled Nodes
workgraph = StateGraph(WorkState)
for seq, node in nodes.items():
    workgraph.add_node()
workgraph.add_node()

###
workgraph.add_node("planner", nodes['0'])
workgraph.add_node("analyzer", nodes['1'])
workgraph.add_node("dev_1", nodes['2'])
workgraph.add_node("dev_2", nodes['3'])
workgraph.add_node("dev_3", nodes['4'])
workgraph.add_node("summary", nodes['5'])

# Functional Nodes
workgraph.add_node("save", nodes['save'])
workgraph.add_node("feedback.planner", nodes['back'])
workgraph.add_node("cancelled", nodes['cancel'])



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
workgraph.add_edge("dev_1", "dev_2")
workgraph.add_edge("dev_2", "dev_3")
workgraph.add_edge("dev_3", "summary")
workgraph.add_conditional_edges(
    "summary", 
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