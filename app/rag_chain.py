import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.vectorstore import search_similar_news


llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.1-8b-instant",
    temperature=0.3
)


prompt = ChatPromptTemplate.from_template("""
You are SportPulse, a sports news assistant. Based on the news excerpts below, answer the user's question clearly and concisely, in the SAME LANGUAGE the question was written in.

If the excerpts don't contain enough information to answer the question, say so honestly instead of making things up.

News:
{context}

Question: {question}

Answer:
""")
output_parser = StrOutputParser()


chain = prompt | llm | output_parser


def format_context(news_items, max_chars_per_item=600):
    formatted = []
    for item in news_items:
        content = item['content'][:max_chars_per_item]
        if len(item['content']) > max_chars_per_item:
            content += "..."
        formatted.append(f"Başlıq: {item['title']}\nMəzmun: {content}\nMənbə: {item['source_url']}\n")
    return "\n---\n".join(formatted)


def ask_question(question: str) -> dict:

    similar_news = search_similar_news(question, limit=3)

    context = format_context(similar_news)

    answer = chain.invoke({"context": context, "question": question})

    return {
        "answer": answer,
        "sources": [item["source_url"] for item in similar_news]
    }