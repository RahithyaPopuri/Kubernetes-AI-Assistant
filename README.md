v# ✦ KubeGPT

## AI Kubernetes Troubleshooting Assistant

KubeGPT is an AI-powered Kubernetes troubleshooting assistant that helps developers diagnose cluster issues using **Retrieval-Augmented Generation (RAG)**.

It combines Kubernetes knowledge retrieval with Large Language Models to provide explanations, troubleshooting steps, and useful commands for common Kubernetes problems.

---

# 🚀 Features

## Kubernetes Troubleshooting

Ask questions about:

- CrashLoopBackOff
- ImagePullBackOff
- OOMKilled
- Pod failures
- Deployments
- Services
- Networking issues
- Kubernetes resources


## AI Powered Diagnosis

KubeGPT provides:

- Problem diagnosis
- Possible root causes
- Recommended solutions
- Kubernetes commands


## RAG Based Knowledge Retrieval

Uses:

- FAISS vector database
- HuggingFace embeddings
- Kubernetes documentation
- LangChain retrieval pipeline


## Interactive Chat Interface

Frontend includes:

- Chat-based interface
- Markdown rendering
- Kubernetes command cards
- Copy command button
- Severity indicators
- Knowledge source display


---

# 🏗️ Architecture


```
User
 |
 |
React Frontend
 |
 |
FastAPI Backend
 |
 |
LangChain RAG Pipeline
 |
 |
FAISS Vector Database
 |
 |
Retrieved Kubernetes Knowledge
 |
 |
Ollama LLM
 |
 |
KubeGPT Response
```


---

# 🛠️ Tech Stack

## Frontend

- React
- Vite
- Axios
- React Markdown
- Lucide Icons


## Backend

- FastAPI
- Python
- LangChain


## AI / ML

- Ollama
- Llama 3.2
- HuggingFace Embeddings
- FAISS


## Knowledge Base

- Kubernetes documentation
- Custom troubleshooting documents


---

# 📂 Project Structure


```
KubeGPT
│
├── backend
│   ├── api.py
│   ├── requirements.txt
│
├── frontend
│   ├── src
│   │   ├── components
│   │   ├── App.jsx
│   │   └── App.css
│   │
│   └── package.json
│
├── documents
│
├── vector_db
│
├── README.md
└── .gitignore
```


---

# ⚙️ Installation


## 1. Clone Repository

```bash
git clone <repository-url>

cd KubeGPT
```


---

# Backend Setup


Move to backend:

```bash
cd backend
```


Create virtual environment:

```bash
python -m venv venv
```


Activate environment:


Windows:

```bash
venv\Scripts\activate
```


Install dependencies:

```bash
pip install -r requirements.txt
```


Start FastAPI:

```bash
uvicorn api:app --reload
```


Backend runs at:

```
http://127.0.0.1:8000
```


---

# Frontend Setup


Move to frontend:

```bash
cd frontend
```


Install packages:

```bash
npm install
```


Run frontend:

```bash
npm run dev
```


---

# 🤖 Ollama Setup


Install Ollama and download the model:

```bash
ollama pull llama3.2
```


Start Ollama before using KubeGPT.


---

# 💡 Example Questions


```
What causes CrashLoopBackOff?

How do I debug a Kubernetes pod?

Why is my pod stuck in Pending?

Explain ImagePullBackOff

How do Kubernetes probes work?
```


---

# 🔮 Future Improvements

Possible future additions:

- Kubernetes cluster connection
- Real-time cluster monitoring
- Helm troubleshooting
- Log analysis
- Prometheus integration
- Multi-user authentication
- Cloud Kubernetes support


---

# 👨‍💻 Author

KubeGPT is built as an AI-powered Kubernetes troubleshooting platform using modern LLM and RAG technologies.
