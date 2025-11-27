from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain.agents import tool, create_react_agent
from langchain_community.tools import TavilySearchResults
import datetime
from langchain import hub

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
search_tool = TavilySearchResults(k=3)

@tool
def get_curr_time(format: str = "%Y-%m-%d %H:%M:%S"):
    """Returns the current date and time in the specified format."""
    curr_time = datetime.datetime.now()
    formatted_time = curr_time.strftime(format)
    return formatted_time

tools = [search_tool, get_curr_time]

react_prompt = hub.pull("hwchase17/react")

runnable = create_react_agent(llm, tools, prompt=react_prompt)
