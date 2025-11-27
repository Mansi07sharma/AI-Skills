from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.embeddings import OpenAIEmbeddings


import os
load_dotenv()

dir_name = os.path.dirname(os.path.abspath(__file__))
file_dir = os.path.join(dir_name,"Docs","story_practice.txt")
chroma_db_dir = os.path.join(dir_name,"db","chromadb")


# embeddings = GoogleGenerativeAIEmbeddings(
#     model="models/embedding-001",
#     google_api_key=os.getenv("GEMINI_API_KEY")
# )

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
print("hello emb dome")
db = Chroma(
    persist_directory=chroma_db_dir,
    embedding_function=embeddings
)

print("db done")

query = "What was Asha’s personality like?"
print(f"query done {query}")

retriver = db.as_retriever(
    search_type="similarity_score_threshold",
    search_kwargs = {"k":1,"score_threshold":0.0}
)
print("Heloo retri done")

find_ans = retriver.invoke(query)
print("Raw output:", find_ans) 
for ans in find_ans:
    print("Response---------")
    print(ans.page_content)
print("final done")    

