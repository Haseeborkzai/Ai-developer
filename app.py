import os
import streamlit as st
from agent import run_research_report

st.set_page_config(
    page_title="AI Research Agent (CrewAI + Groq)",
    page_icon="🔎",
    layout="wide",
)

st.title("🔎 Single-Agent AI Research Assistant")
st.caption("Powered by CrewAI, Groq (`openai/gpt-oss-120b`), DuckDuckGo Search, and Streamlit")

# Check Streamlit Cloud secrets first, then environment variable, then optional sidebar input
secret_key = ""
try:
    secret_key = st.secrets.get("GROQ_API_KEY", "")
except Exception:
    secret_key = ""

env_key = os.getenv("GROQ_API_KEY", "")

with st.sidebar:
    st.header("⚙️ Configuration")
    if secret_key:
        st.success("Using `GROQ_API_KEY` from Streamlit Secrets.")
        api_key = secret_key
    elif env_key:
        st.success("Using `GROQ_API_KEY` from environment.")
        api_key = env_key
    else:
        api_key = st.text_input(
            "Groq API Key",
            type="password",
            help="Get a key from console.groq.com or add GROQ_API_KEY in Streamlit Cloud Secrets.",
        )

    st.markdown("---")
    st.markdown("**Model:** `openai/gpt-oss-120b`")
    st.markdown("**Search Tool:** DuckDuckGo (`ddgs`)")
    st.markdown("**Agent Setup:** Single Agent")

topic = st.text_input(
    "Enter your research topic",
    placeholder="e.g., How solid-state batteries are progressing in 2026",
)

generate_btn = st.button("Generate Research Report", type="primary", disabled=not topic.strip())

if generate_btn:
    if not api_key:
        st.error("Please add `GROQ_API_KEY` in Streamlit Cloud Secrets or enter it in the sidebar.")
    else:
        with st.spinner("Searching DuckDuckGo and writing your report... This may take 20–60 seconds."):
            try:
                report = run_research_report(topic=topic.strip(), groq_api_key=api_key)
                st.success("Report ready!")
                st.markdown("---")
                st.markdown(report)

                st.download_button(
                    label="⬇️ Download Report (.md)",
                    data=report,
                    file_name="research_report.md",
                    mime="text/markdown",
                )
            except Exception as e:
                st.error(f"Something went wrong while generating the report: {e}")
