import os
from typing import Annotated, TypedDict
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END

from dotenv import load_dotenv


# 1. Load apikey
load_dotenv()
API_KEY = os.getenv('GEMINI_API_KEY')

# 2. State definition
class State(TypedDict):
    task: str
    report: str
    approved: bool
    feedback: str

# 3. Model set-up
MODEL = "gemini-2.5-flash"
llm = ChatGoogleGenerativeAI(model=MODEL, temperature=0)
searching_tool = llm.bind_tools([
    {"google_search": {}}
    ])

# 4. Node definition
def research_node(state: State):
    """Gemini가 구글검색을 통해 리포트 작성하게 하는 메서드."""
    print("\n[AI 리서치] 검색 중...")

    # Question reflects on previous feedback
    query = f"주제: {state['task']}. 피드백 반영: {state.get('feedback', '없음')}"

    # Response making
    response = searching_tool.invoke(query)

    return {
        "report": response.content,
        "approved": False,
        "feedback": ""
    }

def cto_review_node(state: State):
    """Human CTO의 최종 승인 단계"""
    print("\n", "=" * 50)
    print(f"[CTO 검토 요청] 생성된 보고서 요약: \n\n{state['report'][:500]}...")
    print("=" * 50)

    user_input = input("\n이 보고서를 승인하시겠습니까? (y/n)")

    if user_input.lower() == 'y':
        print("\n[최종 결과] 승인됨.")
        return {"approved": True}
    
    else:
        feedback = input("수정 및 보완이 필요한 내용을 입력하세요:")
        return {"approved": False, "feedback": feedback}
    
# 5. Workflow graph building
workflow = StateGraph(State)
workflow.add_node("researcher", research_node)
workflow.add_node("cto_review", cto_review_node)

workflow.set_entry_point("researcher")

# Connect edge: Research -> CTO Review
workflow.add_edge("researcher", "cto_review")

# Condition edge: End | Re-search
workflow.add_conditional_edges(
    "cto_review",
    lambda x: "end" if x["approved"] else "researcher",
    {
        "end": END,
        "researcher": "researcher"
    }
)

# App instantitation
app = workflow.compile()

# Run
# initial_state = {"task": "오늘의 시황을 조사해줘."}
# app.invoke(initial_state)


graph = app.get_graph().draw_mermaid_png()
with open("workflow.png", 'wb') as f:
    f.write(graph)