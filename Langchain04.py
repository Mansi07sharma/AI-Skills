from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from langchain_core.runnables import RunnableLambda, RunnableSequence

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

messages=[
    ("system","You are interesting fact tellor on {animal}"),
    ("human","Tell me {fact_num} short fact")
]

prompt_template = ChatPromptTemplate.from_messages(messages)

# Type 1:-> Sequential
    # chain = prompt_template | llm | StrOutputParser()

    # result = chain.invoke({
    #     "animal":"Tiger",
    #     "fact_num":"2"
    # })
    # print(result)


        # INNER WORKING OPTIONAL
        # formate_prompt = RunnableLambda(lambda x: prompt_template.formate_prompt(**x))
        # model_prompt = RunnableLambda(lambda x: llm.invoke(x.to_messages()))
        # parse_output = RunnableLambda(lambda x: x.content)

        # chain = RunnableSequence(first=formate_prompt,middle=[model_prompt],last=parse_output)
        # result = chain.invoke({"animal":"lion","fact_num":2})
        # print(result)

another_template=ChatPromptTemplate.from_messages([
    ("system","you are translater from english to {lang}"),
    ("human","convert this {output}")
])

prepare_for_translate = RunnableLambda( lambda x: {"output":x,"lang":"Hindi"})

chain2 = prompt_template | llm | StrOutputParser() | prepare_for_translate | another_template | llm | StrOutputParser()

result = chain2.invoke({"animal":"Deer","fact_num":2})

print(result)