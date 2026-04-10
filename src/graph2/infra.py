import logging
from collections import deque
from datetime import datetime
from pathlib import Path

from .entities import (
    WorkStateEntity as WSE,
    FeedbackContainerEntity as FCE,
)
from .usecases import (
    UsecaseNode, 
    FeedbackContainer
)
from .utils import get_apikeys, get_llm_model, load_role_config


# Load LLM's API keys
get_apikeys()

# Infra - Nodes
class QueryToLLMNode(UsecaseNode):
    """
    베이스 노드.
    지정된 LLM에게 프롬프트를 쿼리하여 응답을 받아오는 기능을 가짐.

    Args:
        role: 노드의 역할. LLM 응답이 저장될 상태의 키로 사용됨.
        model: 사용할 LLM 모델. 해당 모델의 api key는 별도로 .env 파일에 기재할 것.
        prompt: 프롬프트 템플릿. yaml 파일의 prompt 항목을 참고.

    Returns:
        response: dict{'노드이름': 'LLM 응답'}을 반환. 
        (eg. {'planner': 'LLM이 작성한 기획안'})
    """

    def __init__(
            self, 
            role: str,
            model: str, 
            prompt: str, 
        ) -> dict:

        # self.model = model
        self.role = role
        self.prompt = prompt
        self.model = get_llm_model(model)

    def __call__(self, state: WSE) -> dict:
        # logging.info(f"NormalNode '{self.role}' is processing...\tModel: {self.model}")

        try:
            # 프롬프트를 state에 맞춰 재구성
            prompt = self.prompt.format(**state.model_dump())
            # 지정한 모델에 프롬프트 쿼리
            resp = self.model.invoke(prompt)
            # LLM 결과 반출 및 업데이트
            logging.info(f"NormalNode '{self.role}' returned response.")
            return {
                "current_step": self.role,
                self.role: resp.content
                }
        except Exception as e:
            logging.error(f"Error in NormalNode '{self.role}': {str(e)}")
            raise e


class DecisionNode(UsecaseNode):
    """
    의사결정 노드.
    현재 결과물에 대하여 사용자의 의사를 물어보는 기능을 가짐.
    사용자는 현재 단계에서 승인(1)/반려(2)/거절(3)을 선택할 수 있음.
    * 승인: 다음 단계로 진행
    * 반려: 피드백을 제공하고 특정 노드로 되돌아감
    * 거절: 프로젝트 종료

    Args:
        comment_target: 만약 반려 시, 어떤 노드로 되돌릴지 명시하는 인자.
    Returns:
        response: 
            * Form
            ```
            {
                'current_step': '노드이름', 
                '노드이름_decision': '사용자 의사', 
            }
            ```
    """

    def __call__(self, state: WSE) -> dict:
        # logging.info(f"DecisionNode '{self.role}' is processing...")

        # 현재까지의 결과물 보고
        self.report_until_now(state)
        
        # 사용자의 승인의사 묻기
        decision_value = self.make_decision(state)
        decision_key = "decision." + state.current_step

        # 의사결정 로그
        decision_msg = f"DecisionNode '{decision_key}' was passed as '{decision_value}'."
        logging.info(decision_msg)
            
        # return {decision_key: decision_value}
        return {}

    def report_until_now(self, state: WSE):
        print("\n", "=" * 50)
        print(f"\n\n[현재 단계 보고]\n\n")
        for key, value in state.model_dump().items():
            print(f"<{key}>\n {value}\n")
        print("\n", "=" * 50)

    def make_decision(self, state: WSE) -> str:
        decision = input(f"\n\n[{state.current_step}] 현재 단계의 내역입니다. 승인하시겠습니까?  (1: 승인, 2: 반려, 3: 거절)")
        decision_mapping = {
            "1": "approved",
            "2": "revised",
            "3": "rejected"
        }

        if decision not in decision_mapping:
            print("잘못된 입력입니다. 승인(1), 반려(2), 거절(3) 중 하나를 입력해주세요.")
            return self.make_decision(state)

        # LLM 결과 반출 및 업데이트
        return decision_mapping.get(decision)


class ExportNode(UsecaseNode):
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

    def __call__(self, state: WSE) -> dict:
        # 현재 결과물 저장

        with open(self.exported_path, 'w', encoding='utf-8') as f:
            for key, value in state.items():
                f.write(f"# {key}\n{value}\n\n")

        logging.info(f"Exported to `{self.exported_path}`.")

        return {}
    

class FeedbackNode(UsecaseNode):
    """
    반려 시 피드백을 제공하고 특정 노드로 되돌리는 노드.
    피드백 내용과 어떤 노드로 보낼지 명시하여 인자로 제공할 것.

    Args:
        comment_target: 만약 반려 시, 어떤 노드로 되돌릴지 명시하는 인자.
        feedback_container: 피드백 내용을 저장할 FeedbackContainer 인스턴스.
    """
    def __init__(
            self, 
            comment_target: str,
            feedback_container: FCE,
            ):
        
        self.fbc = feedback_container    
        self.comment_target = comment_target

    def __call__(self, state: WSE) -> dict:
        
        # 만약 DecisionNode에서 반려(2)되면 코멘트 남기기
        comment_value = self.leave_comment(state)
        comment_key = self.comment_target

        # FBC.comment_db에 target node가 있는지 확인. 없으면 추가.
        if not comment_key in self.fbc.comment_db.keys():
            self.fbc.comment_db[comment_key] = deque(maxlen=self.fbc.max_memory)
            logging.info(f"FeedbackNode created '{comment_key}' at comment_db.")
    
        # FBC.comment_db의 target node에 코멘트 추가.
        self.fbc.comment_db[comment_key].append(comment_value)
        logging.info(f"FeedbackNode added comment to '{comment_key}'.")

        return {}

    def leave_comment(self, state: WSE) -> str:
        """반려 시 코멘트를 정형화해주는 메서드.
        * 코멘트가 있는 경우:
        ```
        [Feedback]
        Date: {코멘트를 남긴 시각}
        From: {코멘트를 주는 노드}
        To: {코멘트를 받는 노드}
        Comment: {코멘트 내용}
        ```
        
        * 코멘트가 없는 경우 빈 문자열로 출력.
        """
        # 코멘트 입력받기
        comment_msg = f"\n\n[{state.current_step}] {self.comment_target}에게 보낼 반려 사유를 입력해주세요. (입력하지 않으면 '로 기록됩니다.)"
        comment_body = input(comment_msg)

        # 코멘트 정형화
        comment_body  = comment_body if comment_body.strip() != "" else ""
        if comment_body != "":
            comment_header = "\n\n[Feedback]\n]"
            comment_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            comment_date = f"Date: {comment_date}\n"
            comment_from = f"From: {state.current_step}\n"
            comment_to = f"To: {self.comment_target}\n"
            comment_body = "Comment: " + comment_body + "\n\n"
            full_comment = comment_header + comment_date + comment_from + comment_to + comment_body
        else:
            full_comment = comment_body
        
        return full_comment


class CancelNode(UsecaseNode):
    """
    거절(rejected) 시 종료되는 노드.
    호출 시 프로젝트가 종료되었음을 알리는 로그 및 결과물이 없는 현재 프로젝트 폴더를 삭제함.

    Args:
        cancelled_dirname: 취소된 프로젝트를 청소할 디렉토리 이름.
    """
    def __init__(self, cancelled_dirname):
        ROOT_DIR = Path(__file__).parents[3]
        CREATED_PROJECT_DIR = ROOT_DIR / "created_projects"
        OUTPUT_DIR = CREATED_PROJECT_DIR / cancelled_dirname

        self.cancelled_dir = OUTPUT_DIR
        self.exported_path = OUTPUT_DIR / "output.md"

    def __call__(self, state: WSE) -> dict:
        logging.info("This project has been cancelled. Exiting...")

        # 결과물이 없을 경우 프로젝트 삭제
        if not self.exported_path.exists():
            self.cancelled_dir.rmdir()

        return {}


#  Infra - FeedbackContainer
def create_feedback_container(max_memory: int = 10) -> FeedbackContainer:
    entity = FCE()
    return FeedbackContainer(
        fbc_entity=entity, max_memory=max_memory)

fbc_human = create_feedback_container()
fbc_llm = create_feedback_container()


# Funtions
def setup_qtln_node(yaml_filename: str) -> QueryToLLMNode:
    """
    LLM에게 쿼리를 보내는 노드를 설정하는 메서드.
    YAML의 이름을 인자로 넣으면 해당 YAML의 설정에 따라 프롬프트가 정형화됨.
    YAML에는 role, model, prompt 항목이 있어야 하며, 각각 노드의 역할, 사용할 LLM 모델, 프롬프트 템플릿을 의미함.

    Args:
        yaml_filename: yaml 파일명. prompts 폴더 내에 위치한 파일이어야 함.
    Returns:
        QueryToLLMNode: 인스턴스 반환.
    """
    config = load_role_config(yaml_filename)

    role = config.get('role', None)
    model = config.get('model', None)
    prompt = config.get('prompt', None)

    try:
        return QueryToLLMNode(
            role=role,
            model=model,
            prompt=prompt
        )
    except Exception as e:
        msg_error = f"QueryToLLMNode was given invalid configuration from '{yaml_filename}'. Please check if the yaml file has correct 'role', 'model', and 'prompt' fields."
        logging.error(msg_error)
        raise e

def setup_decision_node():
    """의사결정 노드를 설정하는 메서드."""
    return DecisionNode()

def setup_export_node(exported_dirname: str):
    """프로젝트 저장 노드를 설정하는 메서드."""
    return ExportNode(exported_dirname=exported_dirname)

def setup_feedback_node(comment_target: str, human: bool = True):
    """피드백 노드를 설정하는 메서드."""

    if human:
        return FeedbackNode(
            comment_target=comment_target,
            feedback_container=fbc_human
        )
    else:
        return FeedbackNode(
            comment_target=comment_target,
            feedback_container=fbc_llm
        )

def setup_cancel_node(cancelled_dirname: str):
    """프로젝트 취소 시 종료 노드로 가기 전 현재 프로젝트를 정리하는 노드를 설정하는 메서드."""
    return CancelNode(cancelled_dirname=cancelled_dirname)
