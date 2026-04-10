from pydantic import BaseModel
from dataclasses import dataclass, field
from typing import TypedDict, Any
from collections import deque
from abc import *


class WorkStateEntity(BaseModel):
    # 현재 단계 참조를 위한 변수
    current_step: str = ""
    
    # 그래프 결과 str
    proposal: str = ""
    planner: str = ""
    analyzer: str = ""
    dev1: str = ""
    dev2: str = ""
    dev3: str = ""
    summary: str = ""

    # 의사결정 관련변수


# Feedback Dataclass
@dataclass
class FeedbackContainerEntity:
    """피드백 데이터를 저장하는 개체.
    코멘트를 수취하는 노드를 key로 대응 및 이들에게 피드백을 deque을 value로 대응하여 전달.
    모든 기억을 다 저장하면 부담스러우므로 일단 최근 10개까지만 기억하도록 설계.
    """
    # 코멘트를 {k: deque(), ...} 형태로 관리
    comment_db: dict[str, deque] = field(default_factory=dict)