from typing_extensions import TypedDict, Annotated
from typing import Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()

class joke(TypedDict):
    setup: Annotated[str, ... ,"The setup of the joke"]
    punchline:  Annotated[str, ... ,"The punchline of the joke"]
    rating : Optional[Annotated[int, ... ,"The rating of the joke from 1 to 10"]]

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
chain = llm.with_structured_output(joke)
result = chain.invoke("Tell me a joke.")
print(result)