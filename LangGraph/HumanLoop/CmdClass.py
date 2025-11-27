from langgraph.types import Command
from typing import TypedDict
from langgraph.graph import END, StateGraph

class State(TypedDict):
    text:str

def nodeA(state:State):
    print("Node A")
    return Command(
        goto="nodeB",
        update={
            "text" : state["text"]+"A"
        }
    )
def nodeB(state:State):
    print("Node B")
    return Command(
        goto="nodeC",
        update={
            "text" : state["text"]+"B"
        }
    )
def nodeC(state:State):
    print("Node C")
    return Command(
        goto=END,
        update={
            "text" : state["text"]+"C"
        }
    )

graph = StateGraph(state_schema=State)
graph.add_node("nodeA",nodeA)
graph.add_node("nodeB",nodeB)
graph.add_node("nodeC",nodeC)
graph.set_entry_point("nodeA")

app=graph.compile()
print(app.get_graph().draw_ascii())
response = app.invoke({
    "text":""
})

print(response)


