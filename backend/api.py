import os
import re
import traceback

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate


app = FastAPI(
    title="KubeGPT API",
    description="AI Kubernetes Troubleshooting Assistant"
)


# -----------------------------
# CORS
# -----------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Request Model
# -----------------------------

class Question(BaseModel):
    question: str



# -----------------------------
# Global chatbot instance
# -----------------------------

qa = None



# -----------------------------
# Load KubeGPT
# -----------------------------

def load_chatbot():

    print("STEP 1: Loading embeddings")


    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )


    print("STEP 2: Embeddings loaded")


    db = FAISS.load_local(
        "../vector_db",
        embeddings,
        allow_dangerous_deserialization=True
    )


    print("STEP 3: FAISS vector database loaded")


    retriever = db.as_retriever(
        search_kwargs={
            "k": 4
        }
    )


    print("STEP 4: Retriever created")


    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0
    )


    print("STEP 5: Groq model initialized")


    prompt = PromptTemplate(

        template="""

You are KubeGPT, an expert Kubernetes troubleshooting assistant.

Answer the Kubernetes question using the provided context.

Follow this structure:

## Diagnosis

Explain the issue clearly.


## Root Cause

Explain possible causes.


## Recommended Commands

Explain useful Kubernetes commands.

Do not repeat commands separately because the application extracts them.


## Resolution

Give practical fixes.


Rules:

- Use real Kubernetes knowledge.
- Do not invent Kubernetes resources.
- Use markdown formatting.
- Keep answers practical.


Context:

{context}


Question:

{question}

""",

        input_variables=[
            "context",
            "question"
        ]

    )



    qa_chain = RetrievalQA.from_chain_type(

        llm=llm,

        retriever=retriever,

        chain_type_kwargs={
            "prompt": prompt
        },

        return_source_documents=True

    )


    print("STEP 6: KubeGPT ready")


    return qa_chain





# -----------------------------
# Health Check
# -----------------------------

@app.get("/")
def home():

    return {
        "message": "KubeGPT API is running 🚀"
    }





# -----------------------------
# Ask Endpoint
# -----------------------------

@app.post("/ask")
def ask(question: Question):

    global qa


    try:

        print(
            "Question received:",
            question.question
        )


        if qa is None:

            print("Loading KubeGPT...")

            qa = load_chatbot()



        response = qa.invoke(
            question.question
        )


        answer = response["result"]


        source_documents = response.get(
            "source_documents",
            []
        )


        # -----------------------------
        # Extract kubectl commands
        # -----------------------------

        commands = re.findall(
            r"kubectl\s+[^\n`]+",
            answer
        )


        commands = [
            command.strip()
            for command in commands
        ]


        commands = list(
            dict.fromkeys(commands)
        )



        # -----------------------------
        # Severity
        # -----------------------------

        severity = "healthy"


        warning_words = [

            "error",
            "failed",
            "crash",
            "crashloopbackoff",
            "warning",
            "oom",
            "failure"

        ]


        lower_answer = answer.lower()


        for word in warning_words:

            if word in lower_answer:

                severity = "warning"
                break




        # -----------------------------
        # Sources
        # -----------------------------

        sources = []


        for doc in source_documents:

            source = doc.metadata.get(
                "source",
                "Kubernetes Knowledge Base"
            )

            sources.append(
                os.path.basename(source)
            )



        sources = list(
            dict.fromkeys(sources)
        )



        return {

            "answer": answer,

            "severity": severity,

            "commands": commands,

            "sources": sources

        }





    except Exception as e:


        print("KUBEGPT ERROR")

        traceback.print_exc()


        return {

            "answer":
            f"❌ KubeGPT Error: {str(e)}",

            "severity":
            "warning",

            "commands": [],

            "sources": []

        }