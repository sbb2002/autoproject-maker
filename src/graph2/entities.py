from dataclasses import dataclass
from typing import TypedDict, Any
from abc import *


class WorkState(TypedDict):
    proposal: str
    planner: str
    analyzer: str
    analyzer_decision: str
    dev_1: str
    dev_1_5: str
    dev_2: str
    cto_review: str
    cto_review_decision: str
    save: str
    feedback_b01: str



@dataclass
class NodeContainer:
    node: Any
    node_name: str
    node_seq: int | str

