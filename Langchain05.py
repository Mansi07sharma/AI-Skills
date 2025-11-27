from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnableParallel
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

summary_prompt = ChatPromptTemplate.from_messages([
    ("system","You are a movie critic"),
    ("human","Give me a summary of movie {movie_name}")
])

def plot_analysis(plot):
    plot_prompt = ChatPromptTemplate.from_messages([
        ("system","You are a movie critic"),
        ("human","Anaylse the plot : {plot} and give its strenghts and weeknesses")
    ])
    return plot_prompt.format_prompt(plot = plot)

def character_analysis(characters): 
    character_prompt = ChatPromptTemplate.from_messages([
        ("system","You are a movie critic"),
        ("human","Anaylse the characters : {characters} and give their strenghts and weeknesses")
    ])
    return character_prompt.format_prompt(characters=characters)

def combine(plot,char):
    return f"The plot analysis :\n{plot}\n\nThe character analysis :\n{char}"

chain_analysis_plot = RunnableLambda( lambda plot : plot_analysis(plot)) | llm | StrOutputParser()
chain_anaylsis_char = RunnableLambda( lambda char : character_analysis(char)) | llm | StrOutputParser()

# parallel chaining

chain = (summary_prompt | 
        llm | 
        StrOutputParser() | 
        RunnableParallel(branches={"plot":chain_analysis_plot,"char":chain_anaylsis_char}) | 
        RunnableLambda(lambda x: combine(x["branches"]["plot"],x["branches"]["char"]))
    )

result = chain.invoke({"movie_name":"Hum Aapke hein koun"})

print(result)