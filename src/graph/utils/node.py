import logging
from datetime import datetime
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_anthropic import ChatAnthropic
from langchain_ollama import ChatOllama

from .base import WorkState, BaseNode

import os
from dotenv import load_dotenv
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv('GEMINI_API_KEY')

model_gemini_2_5_flash = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
model_gemini_1_5_pro = ChatGoogleGenerativeAI(model="gemini-1.5-pro")
model_claude = ChatAnthropic(model="claude-sonnet-4-6")
# model_ollama = ChatOllama(model="qwen2.5-coder:7b-instruct-q4_K_M")
model_ollama = ChatOllama(model="fervent_mcclintock/Qwen2.5-Coder-0.5B-Instruct:Q4_K_M")


class NormalNode(BaseNode):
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

        self.model = model
        self.prompt_template = prompt_template
        self.node_name = node_name

        # Model loading
        if "gemini" in model:
            self.model = model_gemini_2_5_flash
        elif "claude" in model:
            self.model = model_claude
        else:
            self.model = model_ollama

    def __call__(self, state: WorkState):
        logging.info(f"NormalNode '{self.node_name}' is processing...\nModel: {self.model}")
        # 프롬프트를 state에 맞춰 재구성
        prompt = self.prompt_template.format(**state)
        # 지정한 모델에 프롬프트 쿼리
        resp = self.model.invoke(prompt)
        # LLM 결과 반출 및 업데이트
        logging.info(f"Node '{self.node_name}' returned response: {resp.content}")
        return {self.node_name: resp.content}
    

class DecisionNode(NormalNode):
    """
    의사결정 노드.
    베이스 노드와 동일하나 호출 시 LLM 응답을 확인하고, 
    사용자에게 이를 승인/반려/거절 의사를 물어보는 기능을 가짐.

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
        logging.info(f"DecisionNode '{self.node_name}' received decision: {decision}")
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


class SaveNode(BaseNode):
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
    

class FeedbackNode:
    """
    반려 시 피드백을 제공하고 특정 노드로 되돌리는 노드.
    피드백 내용과 어떤 노드로 보낼지 명시하여 인자로 제공할 것.
    """
    def __init__(self, **kwargs):
        
        for key, value in kwargs.items():
            setattr(self, key, value)

        super().__init__(**kwargs)


class CancelNode:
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