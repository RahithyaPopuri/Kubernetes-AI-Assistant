from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_documents():

    pdf_path = "../documents/kubernetes.pdf"

    loader = PyPDFLoader(pdf_path)

    documents = loader.load()

    print("Total pages:", len(documents))


    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )


    chunks = splitter.split_documents(documents)

    print("Total chunks:", len(chunks))

    return chunks