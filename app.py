import streamlit as st
import fitz
import pandas as pd
import re
from collections import Counter

st.set_page_config(page_title="Exam Predictor AI", page_icon="📚", layout="wide")

st.title("📚 EXAM PREDICTOR AI")
st.caption("Your intelligent examination analysis dashboard")

st.sidebar.header("Settings")
subject = st.sidebar.text_input("Subject", "Science")
exam = st.sidebar.text_input("Exam", "Term Examination")

st.markdown("### Upload previous question papers")
files = st.file_uploader(
    "Upload PDF question papers",
    type=["pdf"],
    accept_multiple_files=True
)

def extract_text(file):
    document = fitz.open(stream=file.read(), filetype="pdf")
    text = ""
    for page in document:
        text += page.get_text() + "\n"
    return text

if files:
    all_text = ""
    paper_data = []

    for file in files:
        text = extract_text(file)
        all_text += text + "\n"
        paper_data.append({
            "Paper": file.name,
            "Words extracted": len(text.split())
        })

    st.success(f"Successfully analysed {len(files)} paper(s)!")

    st.subheader("📊 Paper Analysis")

    col1, col2, col3 = st.columns(3)

    col1.metric("Papers uploaded", len(files))
    col2.metric("Total words", len(all_text.split()))
    col3.metric("Subject", subject)

    st.dataframe(pd.DataFrame(paper_data), use_container_width=True)

    st.divider()

    st.subheader("🔍 Frequently appearing topics")

    words = re.findall(r'\b[a-zA-Z]{4,}\b', all_text.lower())

    stopwords = {
        "what", "when", "where", "which", "with", "from",
        "this", "that", "these", "those", "their", "there",
        "have", "been", "were", "will", "would", "could",
        "should", "does", "each", "explain", "write", "give",
        "following", "following", "question", "questions",
        "answer", "answers", "marks", "state", "name",
        "define", "describe", "following", "also", "into",
        "about", "your", "them", "then", "than", "such",
        "very", "only", "some", "more", "most", "each"
    }

    filtered = [w for w in words if w not in stopwords]
    frequency = Counter(filtered)

    results = frequency.most_common(20)

    if results:
        df = pd.DataFrame(results, columns=["Topic / Keyword", "Frequency"])
        df["Pattern score"] = (
            df["Frequency"] / df["Frequency"].max() * 100
        ).round(1)

        st.dataframe(df, use_container_width=True)

        st.subheader("📈 Topic frequency chart")
        st.bar_chart(df.set_index("Topic / Keyword")["Frequency"])

        st.subheader("🎯 Revision priorities")

        for index, row in df.head(10).iterrows():
            st.write(
                f"**{index + 1}. {row['Topic / Keyword'].title()}** "
                f"— Pattern score: {row['Pattern score']}%"
            )

        st.caption(
            "Pattern scores are relative keyword-frequency scores, "
            "not probabilities of appearing in your next examination."
        )

    st.divider()
    st.subheader("📄 Extracted paper text")

    with st.expander("View extracted text"):
        st.text_area("Extracted content", all_text, height=350)

    st.download_button(
        "Download extracted analysis",
        df.to_csv(index=False) if results else all_text,
        file_name="exam_analysis.csv",
        mime="text/csv"
    )

else:
    st.info("Upload your previous question papers to begin.")

    st.markdown("""
    ### What this application does
    - Reads previous examination papers.
    - Extracts text from PDFs.
    - Finds frequently occurring keywords.
    - Calculates relative pattern scores.
    - Creates a revision priority list.

    **Supported format:** PDF
    """)
