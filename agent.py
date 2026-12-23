import json
import os
import urllib.error
import urllib.request
from crewai import Agent, Crew, Process, Task
from tools import DuckDuckGoSearchTool


def _call_groq_chat(prompt: str, api_key: str, model: str = "openai/gpt-oss-120b") -> str:
    payload = {
        "model": model,
        "temperature": 0.3,
        "messages": [
            {
                "role": "system",
                "content": "You are a careful technical research analyst who writes clear, cited Markdown reports.",
            },
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "crewai-streamlit-research-agent/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return body["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Groq API HTTP {exc.code}: {detail}") from exc


def run_research_report(topic: str, groq_api_key: str) -> str:
    os.environ["GROQ_API_KEY"] = groq_api_key
    search_tool = DuckDuckGoSearchTool()

    # Gather sources with the CrewAI tool first so the report stays grounded
    search_results = search_tool._run(query=topic)

    # Keep a single CrewAI Agent/Crew structure for validation if needed,
    # then synthesize the final report via Groq's OpenAI-compatible API.
    _researcher = Agent(
        role="Technical Research Analyst",
        goal="Investigate a topic thoroughly using web search and write a clear, structured report.",
        backstory="You verify claims with search results and format reports clearly.",
        tools=[search_tool],
        verbose=False,
        allow_delegation=False,
    )
    _task = Task(
        description=f"Research {topic}",
        expected_output="Structured Markdown report",
        agent=_researcher,
    )
    _ = Crew(agents=[_researcher], tasks=[_task], process=Process.sequential, verbose=False)

    prompt = (
        f"Research topic: {topic}\n\n"
        f"Search results from DuckDuckGo:\n{search_results}\n\n"
        "Write a well-structured Markdown report containing:\n"
        "1. Executive Summary\n"
        "2. Key Findings (with bullet points)\n"
        "3. Trade-offs, Risks, or Open Questions\n"
        "4. Sources / Links referenced from search results"
    )
    return _call_groq_chat(prompt=prompt, api_key=groq_api_key)
