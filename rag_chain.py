from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from dotenv import load_dotenv
import os

load_dotenv()

def load_vectorstore():
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )
    vectorstore = Chroma(
        persist_directory="./chroma_db",
        embedding_function=embeddings
    )
    return vectorstore

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def build_chain():
    vectorstore = load_vectorstore()
    retriever = vectorstore.as_retriever(
        search_kwargs={"k": 4}
    )

    prompt = PromptTemplate.from_template("""
    You are a financial analyst assistant. Use the context below to answer the question.
    Always mention which part of the document your answer came from.
    If you cannot find the answer in the context, say "I could not find that information in the document."

    Context: {context}
    Question: {question}

    Answer:
    """)

    llm = ChatAnthropic(
        model="claude-haiku-4-5-20251001",
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY")
    )

    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain, retriever

if __name__ == "__main__":
    print("Building RAG chain...")
    chain, retriever = build_chain()
    print("Chain ready. Testing with a question...")

    question = "What was Apple's total revenue?"
    answer = chain.invoke(question)
    
    print("\nAnswer:")
    print(answer)
    
    print("\nSources:")
    docs = retriever.invoke(question)
    for doc in docs:
        print(f"- Page {doc.metadata.get('page', 'unknown')}")