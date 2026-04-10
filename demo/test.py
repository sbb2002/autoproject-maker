import os
from typing import Annotated, TypedDict
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, END


# 2. State definition
class State(TypedDict):
    task: str
    report: str
    approved: bool
    feedback: str

# 3. Model set-up
MODEL = "fervent_mcclintock/Qwen2.5-Coder-0.5B-Instruct:Q4_K_M"
llm = ChatOllama(model=MODEL)


def query_node(state: State):
    query = input("무엇을 해볼까요?\n")
    response = llm.invoke(query)
    return {
        "report": response.content
    }

def decision_node(state: State):
    def make_decision(state: State) -> str:
        print(state)
        decision = input(f"\n\n현재 단계의 내역입니다. 승인하시겠습니까?  (1: 승인, 2: 반려, 3: 거절)")
        decision_mapping = {
            "1": "approved",
            "2": "revised",
            "3": "rejected"
        }

        if decision not in decision_mapping:
            print("잘못된 입력입니다. 승인(1), 반려(2), 거절(3) 중 하나를 입력해주세요.")
            return make_decision(state)

        # LLM 결과 반출 및 업데이트
        return decision_mapping.get(decision)
    decision_value = make_decision(state)
    decision_key = "decision"

    print({decision_key: decision_value})
    return {}



# 5. Workflow graph building
workflow = StateGraph(State)
workflow.add_node("query.1", query_node)
workflow.add_node("decision.1", decision_node)
workflow.add_node("query.2", query_node)
workflow.add_node("decision.2", decision_node)
workflow.add_node("query.3", query_node)
workflow.add_node("decision.3", decision_node)

from langgraph.graph import START, END
workflow.add_edge(START, "query.1")
workflow.add_edge("query.1", "decision.1")
workflow.add_conditional_edges(
    "decision.1",
    lambda x: "query.2" if x["approved"] else "query.3" if x["revised"] else END,
    {
        "approved": "query.2",
        "revised": "query.3",
        "rejected": END
    }
)
workflow.add_edge("query.2", "decision.2")
workflow.add_conditional_edges(
    "decision.2",
    lambda x: "query.3" if x["approved"] else "query.1" if x["revised"] else END,
        {
        "approved": "query.3",
        "revised": "query.1",
        "rejected": END
    }
)
workflow.add_edge("query.3", "decision.3")
workflow.add_conditional_edges(
    "decision.3",
    lambda x: END if x["approved"] else "query.2" if x["revised"] else "query.1",
        {
        "approved": END,
        "revised": "query.2",
        "rejected": "query.3"
    }
)


# App instantitation
app = workflow.compile()

graph = app.get_graph().draw_mermaid_png()
with open("workflow_test.png", 'wb') as f:
    f.write(graph)
    print("Drawing flowchart.")

# Run
initial_state = {"task": "오늘의 시황을 조사해줘."}
app.invoke(initial_state)