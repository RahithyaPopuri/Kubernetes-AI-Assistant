from rag import load_documents


chunks = load_documents()


print("\nFirst chunk:\n")

print(chunks[0].page_content)