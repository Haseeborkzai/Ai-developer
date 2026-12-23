# CrewAI Single-Agent Research App

A beginner-friendly Streamlit web app that runs a **single CrewAI research agent** powered by **Groq** (`groq/openai/gpt-oss-120b`) and a custom **DuckDuckGo** search tool (`ddgs`), designed to be deployed straight from **GitHub** to **Streamlit Community Cloud** without local setup.

## Repository Structure

```text
crewai-research-agent/
├── app.py              # Streamlit UI, sidebar fallback, and Markdown export
├── agent.py            # Single CrewAI Agent, Task, Crew, and Groq LLM setup
├── tools.py            # Custom CrewAI BaseTool wrapping ddgs search
├── requirements.txt    # Compatible Python dependencies
└── README.md           # Setup, deployment, and troubleshooting guide
```

## Tech Stack & Compatibility Notes

- **Agent orchestration:** `crewai>=1.0.0` using `LLM(model="groq/openai/gpt-oss-120b")`
- **Search tool:** `ddgs>=9.0.0` wrapped in a `BaseTool` subclass (avoids older LangChain tool wrappers)
- **Web UI:** `streamlit>=1.41.0` with `st.secrets` support

## Step-by-Step Deployment (No Local Machine Required)

### 1. Create the GitHub Repository
1. Go to GitHub and create a new **Public** repository named `crewai-research-agent` (public repos deploy fastest on the free tier).
2. Use **Add file → Create new file** to add `requirements.txt`, `tools.py`, `agent.py`, `app.py`, and `README.md`.
3. Do **not** commit a `.env` file, `.streamlit/secrets.toml`, or any `gsk_...` API key.

### 2. Get a Groq API Key
1. Sign in to the Groq Console and create an API key (`gsk_...`).
2. Confirm `openai/gpt-oss-120b` is available on your account and check current model status before sharing publicly.

### 3. Deploy on Streamlit Community Cloud
1. Sign in at [share.streamlit.io](https://share.streamlit.io) with your GitHub account.
2. Click **Create app**, choose your repository, branch (`main`), and **Main file path** (`app.py`).
3. Open **Advanced settings** (if shown) to pick a supported Python version (default is typically Python 3.12; changing Python later requires recreating the app).
4. Click **Deploy** and watch the build logs on the right if dependency installation needs a minute.

### 4. Configure Groq Secrets
1. In Streamlit Community Cloud, open your app's **Settings → Secrets**.
2. Paste:

```toml
GROQ_API_KEY = "gsk_your_actual_key_here"
```

3. Click **Save**, then **Reboot app** if the running session has not picked up the key.
4. *(Optional testing fallback)* The sidebar accepts a temporary key input, but Secrets is the right place for normal use.

## Rate-Limit & Throttling Fixes

| Symptom | Likely Cause | Practical Fix |
| :--- | :--- | :--- |
| **HTTP 429 / Groq rate-limit errors** | Token-per-minute (TPM) or request bursts on a single long run | Ask for fewer searches in `research_task`, keep `max_results=5`, lower `temperature` slightly, or wait before retrying. |
| **Empty or `Search error:` from DuckDuckGo** | Shared cloud IP throttling or transient network hiccup | Keep `_run()` returning a string (never raising out of `app.py`), retry with a simpler query, or narrow the topic. |
| **Slow or timed-out Streamlit runs** | Large prompts or verbose multi-step loops | Keep `verbose=False`, `allow_delegation=False`, and single-agent sequential execution. |
| **Build failure on deploy** | Typo in `requirements.txt` or missing file path | Check the right-hand deploy logs in Streamlit Cloud and verify `app.py` is at the repo root. |

## Usage

1. Enter a focused research topic (for example: *Compare QUIC vs TCP for real-time video streaming*).
2. Click **Generate Report**.
3. Review the Markdown output and click **Download Report (.md)** to save it.
