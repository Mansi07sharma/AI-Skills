from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
# user_prompt = "Write a fromatted {tone} email applying for {position} at {company} , mentioning {skills} as key strength. keep it to 4 lines max"

# prompt_template = ChatPromptTemplate.from_template(user_prompt)

# prompt = prompt_template.invoke({
#     "tone":"Cold and Professional",
#     "position":"Software Developer 1",
#     "company":"Google",
#     "skills":"Data Structures , MERN Stack and ML"
# })

# print(prompt)

# response = llm.invoke(prompt)

# print(response.content)

messages=[
    ("system","You are a joke teller on {people}"),
    ("human","Tell me {joke_num} jokes")
]

prompt_template=ChatPromptTemplate.from_messages(messages)
prompt= prompt_template.invoke({
    "people":"Teacher",
    "joke_num":2
})

print(prompt)
print(llm.invoke(prompt).content)