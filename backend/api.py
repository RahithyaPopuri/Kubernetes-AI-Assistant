import os
import re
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
        "http://localhost:5173",
        "https://your-vercel-app.vercel.app"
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
# Load KubeGPT
# -----------------------------

def load_chatbot():

    embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={
        "device": "cpu"
    },
    encode_kwargs={
        "normalize_embeddings": True
    }
)


    db = FAISS.load_local(
        "../vector_db",
        embeddings,
        allow_dangerous_deserialization=True
    )


    retriever = db.as_retriever(
        search_kwargs={
            "k": 4
        }
    )


    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0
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

Explain what type of Kubernetes troubleshooting commands are useful.

Do not write actual kubectl commands in this section.
The application will display commands separately.


## Resolution

Give practical fixes.


Rules:

- Use real Kubernetes knowledge.
- Do not invent Kubernetes resources.
- Keep answers practical and concise.
- Use markdown formatting.
- Only use code blocks for YAML or configuration examples.
- Do not put kubectl commands inside explanations.
- Do not put single Kubernetes terms or status names inside code blocks.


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
            "prompt": prompt
        },

        return_source_documents=True

    )


    return qa



qa = None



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

    try:
        global qa
        if qa is None:
            qa = load_chatbot()
            response = qa.invoke(
                question.question
                )


        answer = response["result"]


        source_documents = response.get(
            "source_documents",
            []
        )


        # Remove kubectl code blocks from markdown response
        answer = re.sub(
            r"```(bash|shell)?\s*kubectl.*?```",
            "",
            answer,
            flags=re.DOTALL
        )


        # -----------------------------
        # Extract kubectl commands
        # -----------------------------

        commands = re.findall(
            r"kubectl\s+[^\n`]+",
            response["result"]
        )


        commands = [
            cmd.strip()
            for cmd in commands
            if len(cmd.strip()) > 10
        ]


        commands = list(
            dict.fromkeys(commands)
        )



        # -----------------------------
        # Severity Detection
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

        return {

            "answer": f"❌ KubeGPT Error: {str(e)}",

            "severity": "warning",

            "commands": [],

            "sources": []

        }