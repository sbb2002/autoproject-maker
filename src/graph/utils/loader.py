import yaml
from pathlib import Path
from graph.utils.node import NormalNode, DecisionNode, SaveNode, CancelNode
from graph.utils.base import BaseNode

# Load yaml file as the node's role
def load_role_config(filename: str) -> dict:
    """yaml파일로부터 agent의 역할을 불러오는 메서드."""
    current_path = Path(__file__)
    role_path = current_path.parents[2] / 'prompts' / filename
    with open(role_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    return config

# Node setup
def setup_node(yaml_filename: str, **kwargs) -> BaseNode:
    """
    yaml 파일로부터 노드 설정을 불러오는 메서드.
    node 인자에 따라 NormalNode, StatusNode, SaveNode 중 하나를 반환한다.
    - node="base": 일반 노드 (NormalNode)
    - node="save": 결과 저장 노드 (SaveNode)
    - node="decision": 중간 또는 최종단계에서 사용자의 승인/반려 여부를 묻는 노드 (DecisionNode)
    """
    config = load_role_config(yaml_filename)

    sequence = config.get('sequence', None)
    role = config.get('role', None)
    model = config.get('model', '')
    prompt_template = config.get('prompt', None)
    node = config.get('node', None)

    if node == "base" or node == "normal":
        return NormalNode(
            model=model,
            prompt_template=prompt_template,
            node_name=role
        )
    
    elif node == "decision":
        return DecisionNode(
            model=model,
            prompt_template=prompt_template,
            node_name=role
        )

    elif node =="feedback":
        comment = kwargs.get('comment', '')
        prompt_template = prompt_template + "\n\n[Comment]\n" + comment
        return NormalNode(
            model=model,
            prompt_template=prompt_template,
            node_name=role
        )
    
    else:
        raise ValueError(f"Invalid node type: {node}. Must be 'base', 'save', or 'decision'.")
    
def setup_simple_node(node: str):
    if node == "save":
        return SaveNode(
            exported_dirname="output_code.md"
        )
    elif node == "cancelled":
        return CancelNode(
            cancelled_dirname="cancelled_project"
        )