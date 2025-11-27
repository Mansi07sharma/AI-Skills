from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# messages = [
#     SystemMessage("You are a social media influencer"),
#     HumanMessage("Give the short idea of content to create to engage people")
# ]

# response = llm.invoke(messages)

# print(response.content)

# CREATED LIVE CHAT WITH LLM->---------------------------------------------------
chat_history=[]
system_msg=SystemMessage("You are a friend who knows about Riti, Vidhi and Mansi. They meet in 1st year of btech and now its final year and they are still friends. Vidhi likes too much sweet. Riti likes Bhelpuri and spicy and food. Mansi like chowmin and pizza. They are like budies of each other.")
chat_history.append(system_msg)

while True:
    user_msg=input("You: ")
    if user_msg.lower()=="exit":
        break 
    chat_history.append(HumanMessage(user_msg))
    result = llm.invoke(chat_history)
    response = result.content
    chat_history.append(AIMessage(response))

    print(f"AI: {response}")

print("YOU ENDED CHAT->>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
print(chat_history)