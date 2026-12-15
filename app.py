import streamlit as st
import os
from google import genai
from google.genai import types

st.set_page_config(
    page_title="Plain English",
    page_icon="📄",
    layout="centered"
)

MODEL = "gemini-3.5-flash-lite"

st.title("📄 Plain English")
st.subheader("Complex documents. Simple answers.")

st.write(
    "Understand your medical reports, rental agreements "
    "and insurance policies with the help of AI."
)

# Gemini API connection
api_key = st.secrets.get(
    "GEMINI_API_KEY",
    os.getenv("GEMINI_API_KEY")
)

if not api_key:
    st.error(
        "Gemini API key is missing. "
        "Please configure GEMINI_API_KEY in Streamlit Secrets."
    )
    st.stop()

client = genai.Client(api_key=api_key)

st.divider()
st.header("Upload your document")

document_type = st.selectbox(
    "Select document type",
    [
        "Medical Report",
        "Rental Agreement",
        "Insurance Policy"
    ]
)

language = st.selectbox(
    "Explanation language",
    ["Simple English", "Hindi"]
)

uploaded_file = st.file_uploader(
    "Choose your PDF or image",
    type=["pdf", "png", "jpg", "jpeg"]
)

def analyze_document(file_bytes, mime_type, prompt):
    file_part = types.Part.from_bytes(
        data=file_bytes,
        mime_type=mime_type
    )

    response = client.models.generate_content(
        model=MODEL,
        contents=[prompt, file_part]
    )

    if not response.text:
        raise ValueError("AI returned an empty response.")

    return response.text


if uploaded_file:
    st.success("Document uploaded successfully!")
    st.write("File:", uploaded_file.name)

    if st.button("Analyze My Document", type="primary"):

        with st.spinner("AI is reading your document..."):

            try:
                file_bytes = uploaded_file.getvalue()
                mime_type = uploaded_file.type

                prompt = f"""
You are Plain English, an expert document explanation assistant.

Document type: {document_type}
Language: {language}

Read the uploaded document carefully.

Explain it using this structure:

1. What is this document about?
2. Simple explanation of each important section.
3. Important information and key points.
4. Difficult words explained simply.
5. Important dates, amounts and conditions.
6. Risks, warnings or things to pay attention to.
7. What should the reader do next?

Use clear, simple language.
Do not invent information.
If something is unclear or missing, say so.

For medical reports, explain findings without
giving a diagnosis.

For legal documents, explain without claiming
to provide professional legal advice.

Answer in the selected language.
"""

                explanation = analyze_document(
                    file_bytes,
                    mime_type,
                    prompt
                )

                st.session_state.explanation = explanation
                st.session_state.file_bytes = file_bytes
                st.session_state.mime_type = mime_type
                st.session_state.document_type = document_type
                st.session_state.language = language

            except Exception as e:
                st.error(f"Analysis failed: {str(e)}")


if "explanation" in st.session_state:

    st.divider()
    st.header("📖 Document Explanation")

    st.markdown(st.session_state.explanation)

    st.divider()
    st.header("💬 Ask Questions About Your Document")

    question = st.text_input(
        "What would you like to know?"
    )

    if st.button("Ask AI") and question:

        with st.spinner("Finding your answer..."):

            try:
                question_prompt = f"""
Answer the user's question using only
the uploaded document.

Document type: {st.session_state.document_type}
Language: {st.session_state.language}

Question: {question}

Explain clearly and simply.

If the answer is not in the document,
say that it is not specified.

Do not invent information.
"""

                answer = analyze_document(
                    st.session_state.file_bytes,
                    st.session_state.mime_type,
                    question_prompt
                )

                st.markdown("### AI Answer")
                st.write(answer)

            except Exception as e:
                st.error(f"Question failed: {str(e)}")


st.divider()

st.caption(
    "Plain English AI | Making complex documents simple."
)

st.warning(
    "This tool provides explanations, not medical "
    "diagnoses or professional legal advice."
)
