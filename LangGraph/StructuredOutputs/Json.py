from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()

JSON_Schema={
    "title":"joke",
    "description":"Joke to tell user",
    "type":"object",
    "properties":{
        "setup":{
            "type":"string",
            "description":"The setup of the joke"
        },
        "punchline":{
            "type":"string",
            "description":"The punchline of the joke"
        },
        "rating":{
            "type":"integer",
            "description":"The rating of the joke from 1 to 10"
        }
    }
}

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
chain = llm.with_structured_output(JSON_Schema)
result = chain.invoke("Tell me a joke.")
print(result)
