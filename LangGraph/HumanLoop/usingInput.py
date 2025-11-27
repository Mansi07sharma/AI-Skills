from langgraph.graph import StateGraph, END, add_messages
from typing_extensions import Annotated, TypedDict
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage

load_dotenv()

llm = ChatGroq(model="llama-3.1-8b-instant")

class linkState(TypedDict):
    messages:Annotated[list,add_messages]

graph = StateGraph(state_schema=linkState)

# nodes

def generate_cont(state:linkState):
    return {"messages":llm.invoke(state["messages"])}

def review_cont(state:linkState):
    print(state["messages"][-1])
    user_choice = input("Are you statisfy with this?(Y/N) ")   
    if(user_choice.lower()=="yes"):
        return "post_cont"
    return "collect_feedback"

def post_cont(state:linkState):
    print("This content is going to post !!")
    print(state["messages"][-1]) 
    print("\nSuccessfull posted!!!")

def collect_feedback(state:linkState):
    user = input("What i need to approve? ")
    return {
        "messages":[HumanMessage(content=user)]
    }

# edges
graph.add_node("generate_content",generate_cont)
graph.add_node("post_cont",post_cont)
graph.add_node("collect_feedback",collect_feedback)

graph.set_entry_point("generate_content")
graph.add_conditional_edges("generate_content",review_cont,{"post_cont":"post_cont","collect_feedback":"collect_feedback"})
graph.add_edge("collect_feedback","generate_content")
graph.add_edge("post_cont",END)

app = graph.compile()

print(app.get_graph().draw_mermaid(),app.get_graph().draw_ascii())

response = app.invoke({
    "messages":[HumanMessage(content="Write me a LinkedIn post on AI Agents taking over content creation")]
})

print(response)

