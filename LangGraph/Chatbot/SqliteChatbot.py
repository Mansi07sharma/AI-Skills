from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END, add_messages
from typing import TypedDict, Annotated
from langchain.schema import HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

load_dotenv()

llm = ChatGroq(model="llama-3.1-8b-instant")

class chat_state(TypedDict):
    messages: Annotated [list,add_messages]

graph = StateGraph(state_schema=chat_state)

# nodes
def chatbot(state:chat_state):
    return{
        "messages":[llm.invoke(state["messages"])]
    }

graph.add_node("chatbot",chatbot)
graph.set_entry_point("chatbot")

graph.add_edge("chatbot",END)

# it runs on mnay threads but sqlite needs only one so we need to explicitly false it
sqlit_setup = sqlite3.connect("SqliteSaverDB",check_same_thread=False)
memo_saver = SqliteSaver(sqlit_setup)
# this is threadid which is neccessary to add so that link your chat otherwise check yourself
config = {"configurable":{
    "thread_id":7
}}

app = graph.compile(checkpointer=memo_saver)

print(app.get_graph().draw_mermaid(),app.get_graph().draw_ascii())
print("Your chat is going to start: If you want to end just type **END**")
while True:
    user = input("You: ")
    if(user.lower()=="end"):
        break
    ai = app.invoke({"messages":[HumanMessage(content=user)]},config=config)
    print(f"AI: {ai["messages"][-1].content}")

print("---------------------ENDED-----------------")