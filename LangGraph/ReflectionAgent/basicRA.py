from chains import generation_chain, reflection_chain
from langgraph.graph import END, StateGraph, MessagesState
from langchain.schema import HumanMessage, AIMessage

# create a message graph
# message graph for message menagement and stategraph for state management
# graph = MessageGraph()
graph = StateGraph(state_schema=MessagesState)

REFLECT = "reflect"
GENERATE = "generate"

# creating nodes
# state means list of messages
# state[msgs] use bcz direct cant do
def generate_node(state:MessagesState):
    response =  generation_chain.invoke({
        "messages": state["messages"]
    })

    return {"messages":[AIMessage(content=response.content)]}
# we want to send reflected message to generation node but as human message not ai message
# it will work fine like ai generate ai reflect ... 
# but if we want to do like ai generate human reflect ai generate
# we have to change the role of the message
def reflect_node(state:MessagesState):
    # return reflection_chain.invoke({
    #     "messages": state
    # })
    response = reflection_chain.invoke({
        "messages":state["messages"]
    })
    return {"messages": [HumanMessage(content=response.content)]}

def should_reflect(state:MessagesState):
    if(len(state["messages"])>4):
        return END
    return REFLECT

graph.add_node(GENERATE,generate_node)
graph.add_node(REFLECT,reflect_node)
# creating edges
graph.set_entry_point(GENERATE)
graph.add_conditional_edges(
    GENERATE,
    should_reflect,
    {REFLECT: REFLECT, END: END}
)
graph.add_edge(REFLECT, GENERATE)

app = graph.compile()

# print
print(app.get_graph().draw_mermaid())
print(app.get_graph().draw_ascii())

# invoking the app
result = app.invoke({
    "messages":[HumanMessage(content="AI is taken over the content.")]
})

print(result)