from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
# messages placeholder is used to keep track of the conversation history
generator_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a Twitter techie influencer assistant tasked with writing excellent posts. "
               "Generate the best Twitter post possible based on the user's request. "
               "If the user provides critique, respond with a revised version of previous attempts."),
    MessagesPlaceholder(variable_name="messages"),
])

reflector_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a viral Twitter influencer grading a tweet. "
               "Generate critique and recommendations to improve the tweet. "
               "Always provide detailed recommendations, including requests for length, virality, style, etc."),
    MessagesPlaceholder(variable_name="messages"),
])

# creating chains for thses two
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

generation_chain = generator_prompt | llm
reflection_chain = reflector_prompt | llm