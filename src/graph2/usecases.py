from abc import *
from usecases import WorkState

# Usecase - Node
class UsecaseNode(metaclass=ABCMeta):
    """노드의 유즈케이스.
    각 노드는 인스턴스 호출 시 바로 동작할 수 있도록 설계.
    """
    @abstractmethod
    def __call__(self, state: WorkState):
        """
        Base nodes: 호출 시 LLM에 바로 쿼리를 보냄.
        Feedback nodes: 호출 시 피드백을 인젝션 후 LLM에 쿼리를 보냄.
        Simple nodes: 호출 시 save, cancel과 같이 로컬 내 동작을 수행.
        """
        pass