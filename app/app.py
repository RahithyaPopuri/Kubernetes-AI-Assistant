import streamlit as st

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain_classic.chains import RetrievalQA


# ---------------------------
# Page Configuration
# ---------------------------

st.set_page_config(
    page_title="KubeGPT",
    page_icon="☸️",
    layout="wide"
)


# ---------------------------
# Custom CSS
# ---------------------------

st.markdown(
    """
    <style>

    .main {
        background-color: #0e1117;
    }

    .title {
        font-size: 40px;
        font-weight: bold;
        color: #58a6ff;
    }

    .subtitle {
        color: #aaaaaa;
        font-size: 18px;
    }

    .chat-user {
        background-color: #1f6feb;
        padding: 12px;
        border-radius: 12px;
        margin: 10px;
        color: white;
    }

    .chat-ai {
        background-color: #21262d;
        padding: 12px;
        border-radius: 12px;
        margin: 10px;
        color: white;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ---------------------------
# Header
# ---------------------------

st.markdown(
    '<div class="title">☸ KubeGPT</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your AI Kubernetes Troubleshooting Assistant</div>',
    unsafe_allow_html=True
)


# ---------------------------
# Sidebar
# ---------------------------

with st.sidebar:

    st.header("☸ KubeGPT")

    st.write(
        """
        AI assistant trained on Kubernetes documentation.

        **Architecture**

        🧠 RAG Pipeline  
        📚 FAISS Vector Database  
        🤖 Ollama llama3.2  
        📄 Kubernetes Docs
        """
    )

    st.divider()

    st.write(
        """
        Try asking:

        - What is CrashLoopBackOff?
        - Explain Pods vs Deployments
        - Debug ImagePullBackOff
        - Explain liveness probes
        """
    )


# ---------------------------
# Load RAG System
# ---------------------------

@st.cache_resource
def load_chatbot():

    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )


    db = FAISS.load_local(
        "../vector_db",
        embeddings,
        allow_dangerous_deserialization=True
    )


    retriever = db.as_retriever(
        search_kwargs={"k":4}
    )


    llm = OllamaLLM(
        model="llama3.2"
    )


    qa = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever
    )

    return qa



qa = load_chatbot()


# ---------------------------
# Chat Memory
# ---------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:

    if message["role"] == "user":

        st.markdown(
            f"""
            <div class="chat-user">
            👤 <b>You</b><br>
            {message["content"]}
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
            <div class="chat-ai">
            🤖 <b>KubeGPT</b><br>
            {message["content"]}
            </div>
            """,
            unsafe_allow_html=True
        )


# ---------------------------
# Input
# ---------------------------

question = st.chat_input(
    "Ask a Kubernetes problem..."
)


if question:

    st.session_state.messages.append(
        {
            "role":"user",
            "content":question
        }
    )


    with st.spinner("Analyzing Kubernetes documentation..."):

        response = qa.invoke(question)

        answer = response["result"]


    st.session_state.messages.append(
        {
            "role":"assistant",
            "content":answer
        }
    )


    st.rerun()