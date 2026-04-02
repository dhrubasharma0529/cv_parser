import json
import os

import streamlit as st
from dotenv import load_dotenv

from parsers import extract_text
from llm_client import summarize

load_dotenv()

MAX_FILE_SIZE = 5 * 1024 * 1024


def get_api_key() -> str:
    key = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY")
    if not key:
        st.error("Missing `OPENAI_API_KEY`. Set it in `.env` or `.streamlit/secrets.toml`.")
        st.stop()
    return key


st.set_page_config(page_title="CV Parser", layout="centered")
st.title(" CV Parser")
st.caption("Upload a PDF or DOCX resume for an AI-powered breakdown.")

uploaded = st.file_uploader("Drop your resume here", type=["pdf", "docx"])

if uploaded is None:
    st.stop()

raw_bytes = uploaded.getvalue()

if len(raw_bytes) > MAX_FILE_SIZE:
    st.error(f"File exceeds 5 MB limit ({len(raw_bytes) / 1024 / 1024:.1f} MB uploaded).")
    st.stop()

try:
    text = extract_text(raw_bytes, uploaded.name)
except ValueError as e:
    st.error(str(e))
    st.stop()

if len(text) < 50:
    st.warning("No readable text found. Please ensure the document is not a scanned image.")
    st.stop()

api_key = get_api_key()
with st.spinner("Analysing resume…"):
    try:
        result = summarize(text, api_key)
    except RuntimeError as e:
        st.error(str(e))
        st.stop()

if "error" in result:
    st.warning(result["error"])
    st.stop()

st.subheader(" Raw JSON")
st.markdown(
    '<style>code{white-space:pre-wrap !important;word-break:break-word !important;}</style>',
    unsafe_allow_html=True,
)
st.code(json.dumps(result, indent=2), language="json")
