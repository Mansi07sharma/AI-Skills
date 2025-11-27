from langgraph.graph import StateGraph, END, add_messages
from typing import TypedDict, Annotated
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from langchain_community.tools import TavilySearchResults
from langchain_groq import ChatGroq

search_tool =  TavilySearchResults(max=2)
tool = [search_tool]
llm = ChatGroq(model="llama-3.1-8b-instant")
llm_tools = llm.bind_tools(tools=tool)

class State(TypedDict):
  messages:Annotated[list,add_messages]

def generate_content(state:State):
  return {
      "messages":[llm_tools.invoke(state["messages"])]
  }

def user_agree(state:State):
  last_msg = state["messages"][-1]
  if(hasattr(last_msg,"tool_call")):
    return "tools"
  return END

graph = StateGraph(state_schema=State)
graph.add_node("generate_content",generate_content)
graph.add_node("tools",ToolNode(tool=tool))

graph.set_entry_point("generate_content")
graph.add_conditional_edges("generate_content",user_agree,{"tools":"tools",END:END})
graph.add_edge("tools","generate_content")

memory = MemorySaver()
app = graph.compile(checkpointer=memory)
config = {"configurable":{"thread_id":1}}

print(app.get_graph().draw_ascii())