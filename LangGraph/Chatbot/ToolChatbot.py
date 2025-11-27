from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END, add_messages
from typing import Annotated, TypedDict
from langchain_community.tools import TavilySearchResults
from langgraph.prebuilt import ToolNode
from langchain.schema import HumanMessage

load_dotenv()

class chat_state(TypedDict):
    messages: Annotated[list, add_messages]

search_tool =  TavilySearchResults(max=2)
tools = [search_tool]

llm = ChatGroq(model="llama-3.1-8b-instant")
llm_tools = llm.bind_tools(tools=tools)

# nodes
def chatbot(state:chat_state):
    return{
        "messages":[llm_tools.invoke(state["messages"])]
    }

tool_node = ToolNode(tools=tools)

def isTool(state:chat_state):
    last_msg = state["messages"][-1]
    tool_calls = getattr(last_msg, "additional_kwargs", {}).get("tool_calls", [])
    if tool_calls:
        return "tool_node"
    return END

graph = StateGraph(state_schema=chat_state)
graph.add_node("chatbot",chatbot)
graph.add_node("tool_node",tool_node)

graph.set_entry_point("chatbot")
graph.add_conditional_edges("chatbot",isTool,{"tool_node":"tool_node",END:END})
graph.add_edge("tool_node","chatbot")

app = graph.compile()

print(app.get_graph().draw_mermaid(),app.get_graph().draw_ascii())
print("Your chat is going to start: If you want to end just type **END**")

while True:
    user = input("You: ")
    if(user.lower()=="end"):
        break
    ai = app.invoke({"messages":[HumanMessage(content=user)]})
    print(f"ai: {ai}")

print("---------------------ENDED-----------------")





