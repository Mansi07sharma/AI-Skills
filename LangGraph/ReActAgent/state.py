from typing_extensions import TypedDict, Annotated, Union
import operator
from langchain.schema import AgentAction, AgentFinish

class agent_state(TypedDict):
    input: str
    agent_outcome : Union[AgentAction, AgentFinish, None]
    intermediate_steps: Annotated[list[tuple[AgentAction, str]], operator.add]
