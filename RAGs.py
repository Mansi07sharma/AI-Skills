# INSTALLED CHROMADB BCZ-> it contains all module to create vector db
# INSTALLED LANGCHAIN-CHROMA BCZ-> it is wrapper that connect langchain application to verctor db

import os 
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv
from langchain.embeddings import OpenAIEmbeddings
load_dotenv()

dir_name = os.path.dirname(os.path.abspath(__file__))
file_dir = os.path.join(dir_name,"Docs","story_practice.txt")
chroma_db_dir = os.path.join(dir_name,"db3","chromadb")

#for more file and use meta data( files_dir = os.path.join(dir_name,"Docs"))

# if already chroma vector then no need
if not os.path.exists(chroma_db_dir):
    print("!exist director start->...")

    # step 1-> (bigger file (pdf))
    if not os.path.exists(file_dir):
        raise FileNotFoundError(f"{file_dir} does not exist !!")
    
    # step 1.0 ->(read from file)
    loader = TextLoader(file_dir)
    data = loader.load()

    # more than one file then->
    # documents=[]
    # books = [f for f in os.listdir(files_dir) in f.endswith(".txt")]
    # for book in books:
    # book_dir = os.path.join(files_dir,book)
    # loader = TextLoader(book_dir)
    # data = loader.load()
    # for doc in data :
    # doc.metadata=("souce",book)
    # documents.append(doc)

    # step 2-> (dividing into chunks)
    text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap =50)
    splitted_docs = text_splitter.split_documents(data)

    print(len(splitted_docs))

    for doc in splitted_docs:
        print("-----------------------------------------------------------------------")
        print(doc.page_content)

    #Step 3:- Creating embeddings
    # embeddings = GoogleGenerativeAIEmbeddings(
    #     model="models/embedding-001",
    #     google_api_key=os.getenv("GEMINI_API_KEY")
    # )
    # embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")    
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=os.getenv("OPENAI_API_KEY"))

    db = Chroma.from_documents(
        documents=splitted_docs,
        embedding=embeddings,
        persist_directory=chroma_db_dir
    )
    db.persist()
    # #Step 4:- Creating VectorDB and store embeddings in it
    # vector_db = Chroma.from_documents(
    #     documents=splitted_docs,
    #     embedding=embeddings,
    #     persist_directory=chroma_db_dir
    # )
else :
    print("already exists")    
    
