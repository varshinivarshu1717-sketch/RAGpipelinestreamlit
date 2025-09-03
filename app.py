import streamlit as st
from gpt4all import GPT4All
from PyPDF2 import PdfReader
import requests

# ---------------------------
# Load the GGUF model
# ---------------------------
model = GPT4All("q4_0-orca-mini-3b.gguf", model_path="./models")

# ---------------------------
# Function: Web Search Fallback
# ---------------------------
def web_search(query):
    api_key = "c873a30e27911bbeea78c8485f57b8ef10918fa97970f5a5400cb2ebf67d4c43"
    params = {
        "q": query,
        "api_key": api_key
    }
    try:
        response = requests.get("https://serpapi.com/search.json", params=params)
        if response.status_code == 200:
            results = response.json().get("organic_results", [])
            if results:
                return results[0]["snippet"]
        return "No relevant information found on the web."
    except Exception as e:
        return f"Web search failed: {e}"

# ---------------------------
# Streamlit UI
# ---------------------------
st.set_page_config(page_title="📄 RAG Streamlit App", layout="wide")
st.title("📄 RAG Streamlit App")
st.markdown("Upload PDFs and ask questions! GPT4All will answer using PDF content and fallback to the web if needed.")

# Upload PDFs
uploaded_files = st.file_uploader("Upload PDF files", accept_multiple_files=True, type=["pdf"])

# Extract text from PDFs
documents = []
if uploaded_files:
    for file in uploaded_files:
        pdf = PdfReader(file)
        text = ""
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        documents.append(text)
    st.success(f"✅ Extracted content from {len(documents)} PDF(s).")

# User Question
query = st.text_input("Ask a question about your PDFs:")

if query:
    context = "\n\n".join(documents) if documents else ""
    prompt = f"""Answer the following question based on the context below. 
If the answer is not in the context, say 'I don’t know'.

Context:
{context}

Question: {query}
"""

    # GPT4All response
    with model.chat_session() as session:
        response = session.generate(prompt)

    # Display GPT4All answer
    st.subheader("GPT4All Answer")
    st.write(response)

    # Web fallback if GPT4All doesn't know
    if "I don’t know" in response:
        st.subheader("Web Search Result")
        web_result = web_search(query)
        st.write(web_result)
