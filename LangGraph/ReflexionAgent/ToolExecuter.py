from langchain_community.tools import TavilySearchResults
from langchain_core.messages import ToolMessage, BaseMessage
from langchain.schema import AIMessage, HumanMessage
from typing import List
from dotenv import load_dotenv
import json

load_dotenv()

tavily_tool = TavilySearchResults(max_results=3)

def tool_executer(state: List[BaseMessage]) -> List[BaseMessage]:
    tool_message: AIMessage = state[-1]

    if not hasattr(tool_message, "tool_calls") or not tool_message.tool_calls:
        return []
    
    outputs = []
    for tool in tool_message.tool_calls:
        if tool["name"] in ["AnswerQuestion", "ReviseAnswer"]:
            id = tool["id"]
            search_queries = tool["args"].get("search_queries", [])

            query_results = {}
            for query in search_queries:
                result = tavily_tool.invoke(query)
                query_results[query] = result
            
            outputs.append(
                ToolMessage(
                    content = json.dumps(query_results),
                    tool_call_id=id,
                )
            )
        
    return outputs

test_date = [
    HumanMessage(content="What is the capital of France?"),
    AIMessage(
        content="",
        tool_calls=[
            {
                "name":"AnswerQuestion",
                "id":"1abc",
                "args":{
                    "answer":"",
                    "search_queries":[
                        "capital of France",
                        "largest city in France",
                        "population of Paris"
                    ],
                    "reflection":{
                        "missing":"",
                        "superfluous":""
                    }
                }
            },
        ],
    )
]




