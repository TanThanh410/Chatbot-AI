import os
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings


def load_documents(data_path="data/docs/sample.pdf"):
    loader = PyPDFLoader(data_path)
    documents = loader.load()
    return documents

def create_vectorstore(documents, persist_dir="db"):
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    texts = splitter.split_documents(documents)
    embeddings = OllamaEmbeddings(model="mistral")  # hoặc llama2
    vectorstore = Chroma.from_documents(texts, embeddings, persist_directory=persist_dir)
    return vectorstore

def get_relevant_docs(query, persist_dir="db"):
    embeddings = OllamaEmbeddings(model="mistral")
    vectorstore = Chroma(persist_directory=persist_dir, embedding_function=embeddings)
    docs = vectorstore.similarity_search(query, k=3)
    return docs
