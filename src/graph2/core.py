from pathlib import Path
from langgraph.graph import StateGraph, START, END

from .entities import WorkStateEntity as WSE
from .infra import (
    setup_qtln_node,
    setup_decision_node,
    setup_export_node,
    setup_feedback_node,
    setup_cancel_node
)


# Node definition
def ready_for_qtln_nodes():
    """roles 폴더 내 모든 yaml 파일의 설정을 불러와 dict 형태로 노드들을 반환하는 메서드."""
    ROOT_DIR = Path(__file__).parents[1]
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
node_export = setup_export_node(exported_dirname="default_project")
node_cancel = setup_cancel_node(cancelled_dirname="default_project")


# Workgraph Initialization
workgraph = StateGraph(WSE)

# Add nodes
def add_qtln_nodes(nodes_qtln):
    for role, node in nodes_qtln.items():
        workgraph.add_node(role, node)

def add_feedback_nodes(nodes_feedback):
    for role, node in nodes_feedback.items():
        workgraph.add_node(f"feedback.{role}", node)

def add_decision_nodes(node_names: list):
    node_decision = setup_decision_node()
    for name in node_names:
        workgraph.add_node(f"decision.{name}", node_decision)

add_qtln_nodes(nodes_qtln)
add_feedback_nodes(nodes_feedback)
add_decision_nodes(nodes_qtln.keys())
# workgraph.add_node("decision", node_decision)
workgraph.add_node("export", node_export)
workgraph.add_node("cancel", node_cancel)

# Route definition
class NodeRouter:
    def __init__(
            self, 
            node_before_decision: str,
            node_approved: str,
            node_revised: str
            ):
        
        self.node_before_decision = node_before_decision
        self.node_approved = node_approved
        self.node_revised = node_revised

    def __call__(self, state: WSE):
        return self.route(state)

    def route(self, state: WSE):
        decision = state.model_dump()[self.node_before_decision]
        if decision == "approved": return self.node_approved
        if decision == "revised": return f"feedback.{self.node_revised}"
        return "cancelled"
    
    @property
    def explicit_route(self):
        return {
            "approved": self.node_approved,
            "revised": f"feedback.{self.node_revised}",
            "cancelled": "cancel"
        }
    
# Edges drawing
def set_conditional_route(node_before_decision, node_approved, node_revised):
    router = NodeRouter(
        node_before_decision=node_before_decision,
        node_approved=node_approved,
        node_revised=node_revised
        )
    workgraph.add_conditional_edges(
        node_before_decision,
        router,
        router.explicit_route
    )

workgraph.add_edge(START, "planner")
workgraph.add_edge("planner", "decision.planner")
set_conditional_route("planner", "analyzer", "planner")
workgraph.add_edge("analyzer", "decision.analyzer")
set_conditional_route("analyzer", "dev1", "analyzer")
workgraph.add_edge("dev1", "dev2")
workgraph.add_edge("dev2", "dev3")
workgraph.add_edge("dev3", "summary")
set_conditional_route("summary", "export", "planner")
workgraph.add_edge("export", END)
workgraph.add_edge("cancel", END)
