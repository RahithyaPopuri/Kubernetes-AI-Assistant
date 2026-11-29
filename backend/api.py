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
# Lazy chatbot loading
# -----------------------------


qa = None





def load_chatbot():


    print("Loading KubeGPT...")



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




    llm = ChatGroq(

        model="openai/gpt-oss-20b",

        temperature=0

    )





    prompt = PromptTemplate(

        template="""

You are KubeGPT, an expert Kubernetes troubleshooting assistant.

Answer using the provided Kubernetes knowledge.

Structure:

## Diagnosis

Explain the issue clearly.


## Root Cause

Explain possible causes.


## Recommended Commands

Explain useful kubectl commands.
Do not repeat commands here because the application extracts them separately.


## Resolution

Give practical fixes.


Rules:

- Use real Kubernetes knowledge.
- Do not invent commands.
- Use markdown formatting.
- Be concise and practical.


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



    print("KubeGPT loaded successfully")



    return qa_chain







# -----------------------------
# Health Check
# -----------------------------


@app.get("/")

def home():

    return {

        "message":"KubeGPT API is running 🚀"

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
        # Extract commands
        # -----------------------------


        commands = re.findall(

            r"kubectl\s+[^\n`]+",

            answer

        )



        commands = [

            c.strip()

            for c in commands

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
        # Sources
        # -----------------------------


        sources=[]



        for doc in source_documents:


            source = doc.metadata.get(

                "source",

                "Kubernetes Knowledge Base"

            )


            sources.append(

                os.path.basename(source)

            )



        sources=list(

            dict.fromkeys(sources)

        )






        return {


            "answer": answer,


            "severity": severity,


            "commands": commands,


            "sources": sources


        }





    except Exception as e:


        print("KubeGPT ERROR")

        traceback.print_exc()



        return {


            "answer":

            f"❌ KubeGPT Error: {str(e)}",


            "severity":

            "warning",


            "commands":[],


            "sources":[]


        }