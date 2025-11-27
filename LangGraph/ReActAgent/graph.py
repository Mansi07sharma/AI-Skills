from nodes import reason_node, act_node
from state import agent_state
from langgraph.graph import StateGraph, END
from langchain.schema import AgentFinish


graph = StateGraph(state_schema=agent_state)

# nodes
graph.set_entry_point("reason_node")
graph.add_node("reason_node",reason_node)
graph.add_node("act_node",act_node)

# edges
def should_act(state:agent_state):
    agent_outcome = state["agent_outcome"]
    if isinstance(agent_outcome,AgentFinish):
        return END
    return "act_node"

graph.add_conditional_edges("reason_node",should_act,{"act_node":"act_node",END:END})
graph.add_edge("act_node","reason_node")

app = graph.compile()

print(app.get_graph().draw_mermaid())
print(app.get_graph().draw_ascii())

result = app.invoke({
    "input":"How many days ago was the latest SpaceX launch?",
    "agent_outcome":None,
    "intermediate_steps":[]
})

print(result)