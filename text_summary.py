import streamlit as st
import requests
from PyPDF2 import PdfReader

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2"

def ask_ollama(prompt):
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "num_predict": 1000
        }
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        return response.json().get("response", "No response returned.")
    except requests.exceptions.ConnectionError:
        return "Error: Ollama is not running. Open Ollama first, then run: ollama run llama3.2"
    except requests.exceptions.Timeout:
        return "Error: Ollama took too long to respond."
    except Exception as e:
        return f"Error: {e}"

def extract_text_from_file(file):
    if file.type == "text/plain":
        return file.read().decode("utf-8")

    elif file.type == "application/pdf":
        reader = PdfReader(file)
        text = ""

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

        return text

    return ""

if "summary" not in st.session_state:
    st.session_state.summary = ""

if "further_info" not in st.session_state:
    st.session_state.further_info = ""

if "study_notes" not in st.session_state:
    st.session_state.study_notes = ""

if "summary1" not in st.session_state:
    st.session_state.summary1 = ""

st.title("Text Summarizer")

st.markdown("Upload a text passage to generate a summary.")
file = st.file_uploader("Upload a text file", type=["txt", "pdf"])

text = ""

if file is not None:
    text = extract_text_from_file(file)
    st.text_area("Text Passage", value=text, height=200)

if st.button("Generate Summary"):
    if text.strip() == "":
        st.warning("Please upload a valid text or PDF file first.")
    else:
        prompt = f"""
Summarize the following text with five key points
and important keywords:

{text}
"""
        st.session_state.summary = ask_ollama(prompt)

st.write(st.session_state.summary)

if st.button("Generate Further Information"):
    if text.strip() == "":
        st.warning("Please upload a valid text or PDF file first.")
    else:
        prompt = f"""
Based on the following text, generate further
relevant information:

{text}
"""
        st.session_state.further_info = ask_ollama(prompt)

st.write(st.session_state.further_info)

st.markdown("Study Notes")

if st.button("Generate Study Notes"):
    if st.session_state.further_info.strip() == "":
        st.warning("Please generate further information first.")
    else:
        prompt = f"""
Generate study notes from the following information:

{st.session_state.further_info}

The study notes should contain:
1. Topic title
2. Main concepts
3. Bullet point explanations
4. Examples
5. Final conclusion
"""
        st.session_state.study_notes = ask_ollama(prompt)

st.write(st.session_state.study_notes)

st.download_button(
    label="Download Output",
    data=st.session_state.study_notes,
    file_name="notes.txt",
    mime="text/plain"
)

if st.button("Another Style of Summary"):
    if text.strip() == "":
        st.warning("Please upload a valid text or PDF file first.")
    else:
        prompt = f"""
Summarize the following text in a different style:

{text}
"""
        st.session_state.summary1 = ask_ollama(prompt)

st.write(st.session_state.summary1)