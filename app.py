import streamlit as st
import os
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from docx import Document
from agents import get_llm, validate_document

# Load environment variables
load_dotenv()

# Initialize Gemini LLM
@st.cache_resource
def init_llm():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error("❌ GOOGLE_API_KEY not found. Please set it in .env file")
        st.stop()
    return get_llm(api_key)

llm = init_llm()

# ============================================
# TEXT EXTRACTION
# ============================================

def extract_text_from_pdf(file):
    """Extract text from PDF file"""
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(file):
    """Extract text from DOCX file"""
    doc = Document(file)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text

def extract_text(file):
    """Extract text from uploaded file"""
    file_extension = file.name.split(".")[-1].lower()

    if file_extension == "pdf":
        return extract_text_from_pdf(file)
    elif file_extension == "docx":
        return extract_text_from_docx(file)
    else:
        raise ValueError("Unsupported file format. Please upload PDF or DOCX.")

# ============================================
# STREAMLIT UI
# ============================================

st.set_page_config(page_title="Document Validator", layout="centered")
st.title("📄 AI-Powered Document Validator")
st.write("Upload a document and get intelligent validation feedback")

# File upload
uploaded_file = st.file_uploader(
    "Choose a file",
    type=["pdf", "docx"],
    help="Upload a PDF or DOCX file"
)

if uploaded_file:
    st.success(f"✅ File uploaded: **{uploaded_file.name}**")

    # Extract text
    try:
        document_text = extract_text(uploaded_file)
        st.info(f"📊 Document contains {len(document_text.split())} words")
    except Exception as e:
        st.error(f"❌ Error extracting text: {e}")
        st.stop()

    # Validate button
    if st.button("🔍 Validate Document", use_container_width=True):
        with st.spinner("🤖 Master Agent: Classifying and validating document..."):
            # Master agent: classify + validate using tools
            result = validate_document(document_text, llm)

        st.divider()

        # Display classification
        col1, col2 = st.columns(2)
        with col1:
            st.metric("📋 Detected Document Type", result['doc_type'])
        with col2:
            st.metric("🎯 Classification Confidence", f"{result['confidence']}%")

        st.divider()

        # Display validation results
        st.metric("✨ Validation Score", f"{result['score']}/100")

        st.subheader("💪 Strengths")
        if result["strengths"]:
            for strength in result["strengths"]:
                st.write(f"✅ {strength}")
        else:
            st.write("No strengths identified.")

        st.subheader("⚠️ Problems Found")
        if result["problems"]:
            for problem in result["problems"]:
                st.write(f"❌ {problem}")
        else:
            st.write("✅ No major issues found!")

        st.subheader("💡 Suggestions to Improve")
        if result["suggestions"]:
            for suggestion in result["suggestions"]:
                st.write(f"🔧 {suggestion}")
        else:
            st.write("No suggestions at this time.")

        if result["sample"]:
            with st.expander("📝 Corrected Sample Version"):
                st.markdown(result["sample"])

        st.divider()
        st.success("✅ Validation complete!")
