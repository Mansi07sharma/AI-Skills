from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated
import operator

class state(TypedDict):
    count:int
    sum:int

class decState(TypedDict):
    count:Annotated[int,operator.add]
    sum:Annotated[int,operator.add]
    history:Annotated[list,operator.concat]

graph = StateGraph(state_schema=decState)

def increment_node(state):
    # return {
    #     "count": state["count"] + 1,
    #     "sum": state["sum"] + state["count"] + 1
    # }
    new_count = state["count"] + 1
    return{
        "count": 1,
        "sum": new_count,
        "history":[new_count]
    }

def should_increment(state):
    if state["count"] >= 5:
        return END
    return "INCREMENT"

graph.add_node("INCREMENT", increment_node)
graph.set_entry_point("INCREMENT")
graph.add_conditional_edges(
    "INCREMENT",
    should_increment,
    {"INCREMENT": "INCREMENT", END: END}
)
graph = graph.compile()
result = graph.invoke({
    "count":0,
    "sum":0,
    "history":[]
})
print(result)