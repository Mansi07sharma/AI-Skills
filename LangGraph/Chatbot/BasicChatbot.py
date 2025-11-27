from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END, add_messages
from typing import TypedDict, Annotated
from langchain.schema import HumanMessage

load_dotenv()
# llama is a llm given by facebook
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

app = graph.compile()
print(app.get_graph().draw_mermaid(),app.get_graph().draw_ascii())
print("Your chat is going to start: If you want to end just type **END**")
while True:
    user = input("You: ")
    if(user.lower()=="end"):
        break
    ai = app.invoke({"messages":[HumanMessage(content=user)]})
    print(f"AI: {ai}")

print("---------------------ENDED-----------------")