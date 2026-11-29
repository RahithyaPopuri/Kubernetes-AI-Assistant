import os
import re

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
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
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)



# -----------------------------
# Request Model
# -----------------------------

class Question(BaseModel):

    question: str





# -----------------------------
# Load KubeGPT
# -----------------------------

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
        search_kwargs={
            "k":4
        }
    )



    llm = OllamaLLM(
        model="llama3.2"
    )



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

Explain which Kubernetes commands are useful for troubleshooting.

Important:
- Do not repeat kubectl commands in this section.
- The application will display commands separately.


## Resolution

Give practical fixes.


Rules:

- Use real Kubernetes knowledge.
- Do not invent Kubernetes resources.
- Keep answers practical.
- Use markdown formatting.
- Any kubectl commands should be written clearly.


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



    qa = RetrievalQA.from_chain_type(

        llm=llm,

        retriever=retriever,

        chain_type_kwargs={
            "prompt":prompt
        },

        return_source_documents=True

    )



    return qa





qa = load_chatbot()





# -----------------------------
# Health Check
# -----------------------------

@app.get("/")
def home():

    return {

        "message":
        "KubeGPT API is running 🚀"

    }





# -----------------------------
# Ask
# -----------------------------

@app.post("/ask")
def ask(question: Question):

    try:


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

            cmd.strip()

            for cmd in commands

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

                severity="warning"

                break





        # -----------------------------
        # Clean Sources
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

            "answer":answer,

            "severity":severity,

            "commands":commands,

            "sources":sources

        }




    except Exception as e:


        return {

            "answer":
            f"❌ KubeGPT Error: {str(e)}",

            "severity":
            "warning",

            "commands":[],

            "sources":[]

        }