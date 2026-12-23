import os
from crewai import Agent, Crew, LLM, Process, Task
from crewai.tools import BaseTool
from ddgs import DDGS
from pydantic import Field


class DuckDuckGoSearchTool(BaseTool):
    name: str = "DuckDuckGo Web Search"
    description: str = (
        "Searches the web using DuckDuckGo for a given query and returns "
        "titles, URLs, and short summaries of relevant results."
    )
    max_results: int = Field(default=6, description="Maximum number of search results")

    def _run(self, query: str) -> str:
        try:
            results = DDGS().text(query, max_results=self.max_results)
            if not results:
                return f"No search results found for: {query}"

            formatted = []
            for idx, item in enumerate(results, start=1):
                title = item.get("title", "No Title")
                href = item.get("href", "No URL")
                body = item.get("body", "No summary available.")
                formatted.append(f"{idx}. **{title}**\n   URL: {href}\n   Summary: {body}")

            return "\n\n".join(formatted)
        except Exception as exc:
            return f"Search error occurred: {exc}"


def run_research_report(topic: str, groq_api_key: str) -> str:
    """Runs a single CrewAI research agent using Groq's openai/gpt-oss-120b model."""
    if not groq_api_key or not groq_api_key.strip():
        raise ValueError("GROQ_API_KEY is missing. Please provide a valid Groq API key.")

    # CrewAI reads GROQ_API_KEY from environment variables when using 'groq/...' models
    os.environ["GROQ_API_KEY"] = groq_api_key.strip()

    llm = LLM(
        llm = LLM(
        model="openai/gpt-oss-120b",
        api_key=groq_api_key,
        base_url="https://api.groq.com/openai/v1",
        temperature=0.3,
    )
    )

    search_tool = DuckDuckGoSearchTool(max_results=6)

    research_agent = Agent(
        role="Research Analyst & Report Writer",
        goal=f"Research '{topic}' thoroughly using web search and write a clear, well-structured report.",
        backstory=(
            "You are a careful, objective research analyst. You search the web for current "
            "information, cross-check key points, avoid making up facts, and organize your "
            "findings into an easy-to-read Markdown report with source links."
        ),
        tools=[search_tool],
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )

    research_task = Task(
        description=(
            f"Research the topic: '{topic}'.\n"
            "Use the DuckDuckGo Web Search tool to gather accurate, up-to-date information.\n"
            "Then write a comprehensive Markdown report that includes:\n"
            "1. **Executive Summary** (brief overview)\n"
            "2. **Key Findings** (organized with bullet points or subheadings)\n"
            "3. **Challenges, Risks, or Open Questions** (if applicable)\n"
            "4. **Conclusion**\n"
            "5. **Sources** (list the URLs/titles found during search)"
        ),
        expected_output="A well-structured Markdown research report grounded in DuckDuckGo search results.",
        agent=research_agent,
    )

    crew = Crew(
        agents=[research_agent],
        tasks=[research_task],
        process=Process.sequential,
        verbose=False,
    )

    result = crew.kickoff()
    return str(result)
