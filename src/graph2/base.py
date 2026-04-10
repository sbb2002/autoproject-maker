from pydantic import BaseModel
from dataclasses import dataclass
from typing import TypedDict
from abc import *

class WorkState(BaseModel):
    
    # 현재 상태
    current_step: str

    # Input
    proposal: str

    # Output from nodes
    planner: str
    analyzer: str
    dev1: str
    dev2: str
    dev3: str
    summary: str

class BaseNode(metaclass=ABCMeta):
    @abstractmethod
    def __call__(self, state: WorkState): pass


@dataclass
class NodeContainer:
    node: BaseNode
    node_name: str
    node_seq: int | str