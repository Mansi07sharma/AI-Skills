from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()

class Country(BaseModel):
    name:str = Field(description="The name of the country")
    capital:str = Field(description="The capital city of the country")
    population:int = Field(description="The population of the country")
    famous_dish:str = Field(description="A famous dish from the country")

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

chain = llm.with_structured_output(Country)
result = chain.invoke("Tell me about India in detail.")
print(result)
