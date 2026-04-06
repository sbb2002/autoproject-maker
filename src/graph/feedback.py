from dataclasses import dataclass


@dataclass
class FeedbackToPlanner:
    comment: str = ""

@dataclass
class FeedbackToAnalyzer:
    comment: str = ""

@dataclass
class FeedbackToDev1:
    comment: str = ""

@dataclass
class FeedbackToDev1_5:
    comment: str = ""

@dataclass
class FeedbackToDev2:
    comment: str = ""