from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnableBranch

load_dotenv()

llm = ChatGoogleGenerativeAI(model = "gemini-2.5-flash")

user_review_prompt_check = ChatPromptTemplate.from_messages([
    ("system","You are a helpful ai"),
    ("human","Check the tone(positive, negative, neutral or esclate) of this feedback :{feedback}")
])

positive_feedback = ChatPromptTemplate.from_messages([
    ("system","You are a helpful ai"),
    ("human","Give the reply for this positive feedback :{feedback}")
])

negative_feedback = ChatPromptTemplate.from_messages([
    ("system","You are a helpful ai"),
    ("human","Give the reply for this negative feedback to this feedback :{feedback}")
])

neutral_feedback = ChatPromptTemplate.from_messages([
    ("system","You are a helpful ai"),
    ("human","Give the reply for this neutral feedback to this feedback :{feedback}")
])

esclate_feedback = ChatPromptTemplate.from_messages([
    ("system","You are a helpful ai"),
    ("human","Give the reply for this esclate feedback to this feedback :{feedback}")
])

ai_feedback = RunnableBranch(
    (lambda x: "positive" in x, positive_feedback | llm | StrOutputParser()),
    (lambda x: "negative" in x, negative_feedback | llm | StrOutputParser()),
    (lambda x: "neutral" in x, neutral_feedback | llm | StrOutputParser()),
    esclate_feedback | llm | StrOutputParser(),
)


check_user_prompt = user_review_prompt_check | llm | StrOutputParser()

chain = check_user_prompt | ai_feedback

result = chain.invoke({"feedback":"ok"})

print(result)
