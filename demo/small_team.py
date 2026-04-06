import os
from typing import TypedDict, Literal
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END

from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv('GEMINI_API_KEY')


# 1. 환경 설정
os.environ["GOOGLE_API_KEY"] = API_KEY
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# 2. 상태(State) 정의: 팀 간에 공유될 메모장
class TeamState(TypedDict):
    proposal: str       # CTO 최초 제안
    plan: str           # 기획서
    analysis: str       # 분석 내용 (승인/반려 사유)
    status: str         # 현재 상태 (approved, rejected, etc.)
    dev_concept: str    # 개발1팀 개념 기술
    code: str           # 개발2팀 코드
    cto_decision: str   # CTO 최종 결정 (approve, revise, cancel)

# 3. 각 팀(Node)의 역할 정의
def planner_node(state: TeamState):
    print("\n[기획팀] 아이디어 도출 중...")
    res = llm.invoke(
        f"제안: {state['proposal']}\n분석팀 의견: {state.get('analysis', '없음')}\n위 내용을 바탕으로 상세 기획안을 작성해줘.")
    return {"plan": res.content}

def analyzer_node(state: TeamState):
    print("\n[분석팀] 기획안 검토 중...")
    # 실제로는 LLM이 논리적 결함을 체크하게 함
    res = llm.invoke(
        f"기획안: {state['plan']}\n이 기획이 타당하면 '승인', 부족하면 '반려'와 사유를 써줘.")
    status = "approved" if "승인" in res.content else "rejected"
    return {"analysis": res.content, "status": status}

def dev1_node(state: TeamState):
    print("\n[개발1팀] 시스템 아키텍처 설계 중...")
    res = llm.invoke(
        f"기획안: {state['plan']}\n이 기획을 구현하기 위한 개념적 설계를 작성해줘.")
    return {"dev_concept": res.content}

def dev2_node(state: TeamState):
    print("\n[개발2팀] 코드 구현 중...")
    res = llm.invoke(
        f"설계안: {state['dev_concept']}\n실제 작동하는 코드를 작성해줘.")
    return {"code": res.content}

def cto_final_review_node(state: TeamState):
    print("\n" + "="*50)
    print(f"[CTO 최종 검토]\n개념설계: {state['dev_concept']}...\n코드: {state['code']}...")
    decision = input("\n결정하세요 (1:승인, 2:반려, 3:거절): ")
    
    mapping = {"1": "approve", "2": "revise", "3": "cancel"}
    return {"cto_decision": mapping.get(decision, "cancel")}

def save_node(state: TeamState):
    print("\n[시스템] 결과 저장 중...")
    with open("output_code.py", "w", encoding="utf-8") as f:
        f.write(state["code"])
    return state

# 4. 조건부 로직 (Router)
def route_after_analysis(state: TeamState):
    return "planner" if state["status"] == "rejected" else "dev_1"

def route_after_cto(state: TeamState):
    decision = state["cto_decision"]
    if decision == "approve": return "save"
    if decision == "revise": return "planner" # 1번(제안) 대신 기획단계로 복귀 (유연성)
    return "reject" # 거절 시 종료

# 5. 그래프 구축
workflow = StateGraph(TeamState)

workflow.add_node("planner", planner_node)
workflow.add_node("analyzer", analyzer_node)
workflow.add_node("dev_1", dev1_node)
workflow.add_node("dev_2", dev2_node)
workflow.add_node("cto_review", cto_final_review_node)
workflow.add_node("save", save_node)

workflow.set_entry_point("planner")

# 연결 및 조건 설정
workflow.add_edge("planner", "analyzer")
# workflow.add_conditional_edges("analyzer", route_after_analysis)
workflow.add_conditional_edges(
    "analyzer", 
    route_after_analysis,
    {
        "planner": "planner", 
        "dev_1": "dev_1"
    }
)
workflow.add_edge("dev_1", "dev_2")
workflow.add_edge("dev_2", "cto_review")
# workflow.add_conditional_edges("cto_review", route_after_cto)
workflow.add_conditional_edges(
    "cto_review", 
    route_after_cto,
    {
        "planner": "planner",
        "save": "save",
        "reject": END  # END도 명시해주는 것이 좋습니다.
    }
)
workflow.add_edge("save", END)

app = workflow.compile()

# 6. 실행 및 시각화 저장
with open("complex_workflow.png", "wb") as f:
    f.write(app.get_graph().draw_mermaid_png())

print("시각화 완료: complex_workflow.png를 확인하세요.")
app.invoke({"proposal": "사용자의 기분을 파악해서 음악을 추천해주는 파이썬 앱을 만들자."})