import logging
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_anthropic import ChatAnthropic
from langchain_ollama import ChatOllama

from entities import WorkState
from usecases import UsecaseNode
from utils import get_apikeys, get_llm_model

get_apikeys()
# import os
# from dotenv import load_dotenv
# load_dotenv()
# os.environ["GOOGLE_API_KEY"] = os.getenv('GEMINI_API_KEY')
# from utils import load_role_config


# Node setup
def setup_node(yaml_filename: str, **kwargs) -> NormalNode:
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
    
# Infra - Nodes
class NormalNode(UsecaseNode):
    """
    베이스 노드.
    지정된 LLM에게 프롬프트를 쿼리하여 응답을 받아오는 기능을 가짐.

    Args:
        model: 사용할 LLM 모델. 해당 모델의 api key는 별도로 .env 파일에 기재할 것.
        prompt_template: 프롬프트 템플릿. yaml 파일의 prompt 항목을 참고.
        node_name: 노드의 이름. LLM 응답이 저장될 상태의 키로 사용됨.

    Returns:
        response: dict{'노드이름': 'LLM 응답'}을 반환. 
        (eg. {'planner': 'LLM이 작성한 기획안'})
    """

    def __init__(
            self, 
            model: str, 
            prompt_template: str, 
            node_name: str
        ) -> dict[str, str]:

        # self.model = model
        self.model = get_llm_model(model)
        self.prompt_template = prompt_template
        self.node_name = node_name

    def __call__(self, state: WorkState):
        logging.info(f"NormalNode '{self.node_name}' is processing...\tModel: {self.model}")

        try:
            # 프롬프트를 state에 맞춰 재구성
            prompt = self.prompt_template.format(**state)
            # 지정한 모델에 프롬프트 쿼리
            resp = self.model.invoke(prompt)
            # LLM 결과 반출 및 업데이트
            logging.info(f"NormalNode '{self.node_name}' returned response.")
            return {self.node_name: resp.content}
        except Exception as e:
            logging.error(f"Error in NormalNode '{self.node_name}': {str(e)}")
            raise e


class DecisionNode(NormalNode):
    """
    의사결정 노드.
    현재 결과물에 대하여 사용자의 의사를 물어보는 기능을 가짐.
    사용자는 현재 단계에서 승인(1)/반려(2)/거절(3)을 선택할 수 있음.
    * 승인: 다음 단계로 진행
    * 반려: 피드백을 제공하고 특정 노드로 되돌아감
    * 거절: 프로젝트 종료

    Args:
        model: 사용할 LLM 모델. 해당 모델의 api key는 별도로 .env 파일에 기재할 것.
        prompt_template: 프롬프트 템플릿. yaml 파일의 prompt 항목을 참고.
        node_name: 노드의 이름. LLM 응답이 저장될 상태의 키로 사용됨.
    Returns:
        response: dict{'노드이름': 'LLM 응답', '노드이름_decision': '사용자 의사'}을 반환. 
        (eg. {'analyzer': 'LLM이 작성한 분석 내용', 'analyzer_decision': 'approved'})
    """

    def __init__(self, **kwargs):
        
        for key, value in kwargs.items():
            setattr(self, key, value)

        super().__init__(**kwargs)

    def __call__(self, state: WorkState):
        logging.info(f"DecisionNode '{self.node_name}' is processing...\nModel: {self.model}")

        try:
            # 프롬프트를 state에 맞춰 재구성
            prompt = self.prompt_template.format(**state)

            # 지정한 모델에 프롬프트 쿼리
            resp = self.model.invoke(prompt)

            # 승인여부
            print(f"\n\n[현재 단계 보고]\n")
            for key, value in state.items():
                print(f"<{key}>\n {value}\n\n")
            decision = self.make_decision()
            decision_key = self.node_name + "_decision"

            logging.info(f"DecisionNode '{self.node_name}' received decision.")
            
            return {
                self.node_name: resp.content,
                decision_key: decision
            }

    def make_decision(self):
        decision = input(f"[{self.node_name}] 현재 단계를 승인하시겠습니까?  (1: 승인, 2: 반려, 3: 거절)")
        decision_mapping = {
            "1": "approved",
            "2": "rejected",
            "3": "cancelled"
        }

        # LLM 결과 반출 및 업데이트
        return decision_mapping.get(decision)


class SaveNode(UsecaseNode):
    """
    프로젝트 저장 노드.
    호출 시 지정된 경로에 현재 결과물을 저장함.

    Args:
        exported_path: 현재 결과물을 저장할 경로
    """
    def __init__(self, exported_dirname: str):
        ROOT_DIR = Path(__file__).parents[3]
        CREATED_PROJECT_DIR = ROOT_DIR / "created_projects"
        OUTPUT_DIR = CREATED_PROJECT_DIR / exported_dirname
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        self.exported_path = OUTPUT_DIR / "output.md"

    def __call__(self, state: WorkState):
        # 현재 결과물 저장
        logging.info(f"Saved to {self.exported_path}.")

        with open(self.exported_path, 'w', encoding='utf-8') as f:
            for key, value in state.items():
                f.write(f"# {key}\n{value}\n\n")

        return state
    

class FeedbackNode(UsecaseNode):
    """
    반려 시 피드백을 제공하고 특정 노드로 되돌리는 노드.
    피드백 내용과 어떤 노드로 보낼지 명시하여 인자로 제공할 것.
    """
    def __init__(self, **kwargs):
        
        for key, value in kwargs.items():
            setattr(self, key, value)

        super().__init__(**kwargs)


class CancelNode(UsecaseNode):
    """
    거절 시 종료되는 노드.
    호출 시 프로젝트가 종료되었음을 알리는 로그 및 결과물이 없는 현재 프로젝트 폴더를 삭제함.
    """
    def __init__(self, cancelled_dirname):
        ROOT_DIR = Path(__file__).parents[3]
        CREATED_PROJECT_DIR = ROOT_DIR / "created_projects"
        OUTPUT_DIR = CREATED_PROJECT_DIR / cancelled_dirname

        self.cancelled_dir = OUTPUT_DIR
        self.exported_path = OUTPUT_DIR / "output.md"

    def __call__(self, state: WorkState):
        logging.info("This project has been cancelled. Exiting...")

        # 결과물이 없을 경우 프로젝트 삭제
        if not self.exported_path.exists():
            self.cancelled_dir.rmdir()

        return state