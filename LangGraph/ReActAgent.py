# ReAct Agent for lanchain then will see for langgraph
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain.agents import initialize_agent , tool
from langchain_community.tools import TavilySearchResults
import datetime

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
# infinte loop--------
# tools =[search_tool]

agent = initialize_agent(tools, llm, agent="zero-shot-react-description", verbose=True)
# verbose true means it will show the thought process of the agent
agent.invoke("When was spacex's last launch and how many days ago was that from this instant")