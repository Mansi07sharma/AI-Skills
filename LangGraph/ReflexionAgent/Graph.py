from langgraph.graph import StateGraph, MessagesState, END
from ResponderAgent import responder_chain, revisor_chain
from ToolExecuter import tool_executer  
from dotenv import load_dotenv
from langchain.schema import HumanMessage, AIMessage
from langchain_core.messages import ToolMessage
from typing import List

load_dotenv()

graph = StateGraph(state_schema=MessagesState)
MAX_TOOL_ITERATIONS = 2 

# ---------- Nodes ----------
def responder_node(state: MessagesState):
    response = responder_chain.invoke({"messages": state["messages"]})
    return {"messages": [response]}

def tool_executer_node(state: MessagesState):
    tool_messages: List[ToolMessage] = tool_executer(state["messages"])
    return {"messages": tool_messages}

def revisor_node(state: MessagesState):
    response = revisor_chain.invoke({"messages": state["messages"]})
    return {"messages": [response]}


graph.add_node("responder", responder_node)
graph.add_node("tool_executer", tool_executer_node)
graph.add_node("revisor", revisor_node)

# ---------- Edges ----------
def should_execute_tools(state: MessagesState):
    tool_count = sum(isinstance(msg, ToolMessage) for msg in state["messages"])
    if tool_count >= MAX_TOOL_ITERATIONS:
        return END
    return "tool_executer"

graph.set_entry_point("responder")
graph.add_edge("responder", "tool_executer")
graph.add_edge("tool_executer", "revisor")
graph.add_conditional_edges("revisor", should_execute_tools, {END: END, "tool_executer": "tool_executer"})

app = graph.compile()

print(app.get_graph().draw_mermaid())
print(app.get_graph().draw_ascii())


result = app.invoke({
    "messages": [HumanMessage(content="Write me a blog post on how small businesses can leverage AI to grow.")]
})

print(result)
