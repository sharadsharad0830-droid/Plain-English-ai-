import streamlit as st
import os
import base64
from pypdf import PdfReader
from openai import OpenAI

st.set_page_config(
    page_title="Plain English",
    page_icon="📄",
    layout="centered"
)

st.title("📄 Plain English")
st.subheader("Complex documents. Simple answers.")

st.write(
    "Understand your medical reports, rental agreements "
    "and insurance policies with the help of AI."
)

# API connection
api_key = st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY"))

if not api_key:
    st.error("OpenAI API key is missing. Please configure it.")
    st.stop()

client = OpenAI(api_key=api_key)

st.divider()

st.header("Upload your document")

document_type = st.selectbox(
    "Select document type",
    ["Medical Report", "Rental Agreement", "Insurance Policy"]
)

language = st.selectbox(
    "Explanation language",
    ["Simple English", "Hindi"]
)

uploaded_file = st.file_uploader(
    "Choose your PDF or image",
    type=["pdf", "png", "jpg", "jpeg"]
)

def extract_pdf(file):
    reader = PdfReader(file)
    text = ""

    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"

    return text

if uploaded_file:
    st.success("Document uploaded successfully!")
    st.write("File:", uploaded_file.name)

    if st.button("Analyze My Document", type="primary"):

        with st.spinner("AI is reading your document..."):

            try:
                if uploaded_file.type == "application/pdf":
                    document_text = extract_pdf(uploaded_file)

                    if not document_text.strip():
                        st.error(
                            "No readable text found. "
                            "This may be a scanned PDF."
                        )
                        st.stop()

                    document_text = document_text[:60000]

                    content = [{
                        "type": "input_text",
                        "text": document_text
                    }]

                else:
                    image_data = base64.b64encode(
                        uploaded_file.getvalue()
                    ).decode("utf-8")

                    mime = uploaded_file.type

                    content = [
                        {
                            "type": "input_text",
                            "text": "Please read and explain this document."
                        },
                        {
                            "type": "input_image",
                            "image_url": f"data:{mime};base64,{image_data}"
                        }
                    ]

                prompt = f"""
                You are Plain English, a document explanation assistant.

                Document type: {document_type}
                Language: {language}

                Explain the uploaded document in detail.

                Follow this structure:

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
                """

                response = client.responses.create(
                    model="gpt-4.1-mini",
                    input=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "input_text",
                                    "text": prompt
                                },
                                *content
                            ]
                        }
                    ]
                )

                explanation = response.output_text

                st.session_state.explanation = explanation
                st.session_state.document_content = content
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
                Answer the user's question using only the
                uploaded document.

                Document type: {st.session_state.document_type}
                Language: {st.session_state.language}

                Question: {question}

                Explain clearly and simply.
                If the answer is not in the document,
                say that it is not specified.
                """

                answer = client.responses.create(
                    model="gpt-4.1-mini",
                    input=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "input_text",
                                    "text": question_prompt
                                },
                                *st.session_state.document_content
                            ]
                        }
                    ]
                )

                st.markdown("### AI Answer")
                st.write(answer.output_text)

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
