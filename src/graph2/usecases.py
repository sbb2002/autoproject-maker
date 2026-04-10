import logging
from collections import deque
from abc import *

from .entities import (
    WorkStateEntity as WSE,
    FeedbackContainerEntity as FCE,
    )

# Usecase - Node
class UsecaseNode(metaclass=ABCMeta):
    """노드의 유즈케이스.
    각 노드는 인스턴스 호출 시 바로 동작할 수 있도록 설계.
    """
    @abstractmethod
    def __call__(self, state: WSE) -> dict:
        """예시 :
        Base nodes: 호출 시 LLM에 바로 쿼리를 보냄.
        Feedback nodes: 호출 시 피드백을 인젝션 후 LLM에 쿼리를 보냄.
        Simple nodes: 호출 시 save, cancel과 같이 로컬 내 동작을 수행.
        """
        pass

# Usecase - FeedbackContainer
class FeedbackContainer:
    """피드백을 저장하는 컨테이너.
    각 노드별로 최대 10개의 피드백을 저장하도록 설계.
    """
    def __init__(self, fbc_entity: FCE, max_memory: int = 10):
        self.fbc = fbc_entity
        self.max_memory = max_memory

    def add_comment(self, comment_key, comment_value):
        """피드백을 저장하는 메서드.
        comment는 {k: v} 형태로 제공되어야 하며, k는 피드백을 받을 노드의 이름, v는 피드백 내용이어야 함.
        """
        # FBC.comment_db에 target node가 있는지 확인. 없으면 추가.
        if not comment_key in self.fbc.comment_db.keys():
            self.fbc.comment_db[comment_key] = deque(maxlen=self.max_memory)
            logging.info(f"FeedbackContainer created '{comment_key}' at comment_db.")
    
        # FBC.comment_db의 target node에 코멘트 추가.
        if comment_value != "":
            self.fbc.comment_db[comment_key].append(comment_value)
            logging.info(f"FeedbackContainer added comment to '{comment_key}'.")
