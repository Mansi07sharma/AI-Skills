from runnable import runnable, tools
from state import agent_state


def reason_node(state:agent_state):
    agent_outcome = runnable.invoke(state)
    return {
        "agent_outcome": agent_outcome
    }

def act_node(state:agent_state):
    agent_action = state["agent_outcome"]
    
    # tools execution logic here
    tool_name = agent_action.tool
    tool_input = agent_action.tool_input
    tool_function = None

    for tool in tools:
        if tool_name == tool.name:
            tool_function = tool
            break
    
    # **means fun(a,b,c..)
    if tool_function:
        if (isinstance(tool_input,dict)):
            output = tool_function.invoke(**tool_input)
        else:
            output = tool_function.invoke(tool_input)
    else:
        output = f"{tool_name} not found !!"

    return {
        "intermediate_steps": [[agent_action, str(output)]]
    }