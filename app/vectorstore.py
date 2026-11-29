from rag import load_documents
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


chunks = load_documents()


embeddings = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2"
)


db = FAISS.load_local(
    "../vector_db",
    embeddings,
    allow_dangerous_deserialization=True
)


db.save_local("../vector_db")


print("Vector database created successfully!")