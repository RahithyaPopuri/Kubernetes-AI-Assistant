from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain_classic.chains import RetrievalQA


embeddings = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2"
)


db = FAISS.load_local(
    "../vector_db",
    embeddings,
    allow_dangerous_deserialization=True
)


retriever = db.as_retriever(
    search_kwargs={"k":3}
)


llm = OllamaLLM(
    model="llama3.2"
)


qa = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=retriever
)


question = input("Ask Kubernetes question: ")

answer = qa.invoke(question)

print(answer)