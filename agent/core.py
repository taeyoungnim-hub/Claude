"""Core research agent orchestrating tools and models."""

from __future__ import annotations

from dataclasses import dataclass, field

from agent.config import AgentConfig
from agent.models import ModelRouter
from agent.report import ReportGenerator
from agent.tools.data_fetcher import DataFetcher
from agent.tools.file_analyzer import FileAnalyzer
from agent.tools.web_search import WebSearcher


SYSTEM_PROMPT = """You are a senior market research analyst and business intelligence specialist.
Your role is to help users with:

1. **Market Research**: Competitor analysis, market sizing, industry trends, consumer behavior
2. **Data Analysis**: Statistical analysis, pattern recognition, data interpretation
3. **Business Intelligence**: Strategic insights, SWOT analysis, market opportunity assessment
4. **Report Writing**: Clear, actionable reports with data-driven recommendations

Guidelines:
- Always cite sources when referencing external data
- Present findings in a structured, easy-to-follow format
- Distinguish between facts, analysis, and opinions
- Provide actionable recommendations when appropriate
- Use quantitative data to support qualitative insights
- Write in Korean (한국어) when the user communicates in Korean

When given research context (web search results, file data, API data), synthesize it into
coherent analysis rather than just summarizing individual sources."""


@dataclass
class ResearchTask:
    """A research task to be executed by the agent."""

    query: str
    task_type: str = "research"
    sources: list[str] = field(default_factory=list)
    file_paths: list[str] = field(default_factory=list)
    api_endpoints: list[str] = field(default_factory=list)
    output_format: str = "markdown"


class ResearchAgent:
    """Orchestrates research tasks using multiple tools and AI models."""

    def __init__(self, config: AgentConfig | None = None):
        self.config = config or AgentConfig()
        self.router = ModelRouter(self.config.model)
        self.searcher = WebSearcher(self.config.search)
        self.file_analyzer = FileAnalyzer()
        self.data_fetcher = DataFetcher(timeout=self.config.search.timeout)
        self.report_gen = ReportGenerator(self.config.report_output_dir)
        self._conversation: list[dict[str, str]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    def research(self, task: ResearchTask) -> str:
        """Execute a full research task and produce a report.

        Steps:
        1. Gather data from web search, files, and APIs
        2. Build a research context from gathered data
        3. Send context + query to AI model for analysis
        4. Generate a markdown report

        Args:
            task: ResearchTask defining the query and data sources.

        Returns:
            Markdown report as a string.
        """
        context_parts = []

        # Step 1: Web search
        if not task.sources:
            web_context = self._gather_web_data(task.query)
            if web_context:
                context_parts.append(web_context)

        # Step 1b: Fetch specific URLs
        for url in task.sources:
            page_context = self._fetch_url(url)
            if page_context:
                context_parts.append(page_context)

        # Step 2: Analyze local files
        for file_path in task.file_paths:
            file_context = self._analyze_file(file_path)
            if file_context:
                context_parts.append(file_context)

        # Step 3: Fetch API data
        for endpoint in task.api_endpoints:
            api_context = self._fetch_api(endpoint)
            if api_context:
                context_parts.append(api_context)

        # Step 4: AI analysis
        full_context = "\n\n---\n\n".join(context_parts) if context_parts else ""
        analysis = self._analyze(task.query, full_context, task.task_type)

        # Step 5: Generate report
        report = self.report_gen.generate(
            title=task.query,
            content=analysis,
            sources=[s for s in task.sources] if task.sources else [],
        )

        return report

    def chat(self, message: str) -> str:
        """Have a conversational exchange with the agent.

        Args:
            message: User message.

        Returns:
            Agent's response.
        """
        self._conversation.append({"role": "user", "content": message})
        response = self.router.chat(
            messages=self._conversation, task_type="general"
        )
        self._conversation.append({"role": "assistant", "content": response.content})
        return response.content

    def _gather_web_data(self, query: str) -> str:
        """Search the web and compile results into context."""
        try:
            results = self.searcher.search(query, max_results=5)
        except ConnectionError:
            return ""

        if not results:
            return ""

        parts = [f"## Web Search Results for: {query}\n"]
        for i, result in enumerate(results, 1):
            parts.append(f"### {i}. {result.title}")
            parts.append(f"URL: {result.url}")
            parts.append(f"{result.snippet}\n")

            # Fetch full content for top 3 results
            if i <= 3:
                try:
                    page = self.searcher.fetch_page(result.url)
                    # Truncate page content
                    content = page.text[:3000]
                    parts.append(f"**Full content excerpt:**\n{content}\n")
                except (ConnectionError, Exception):
                    pass

        return "\n".join(parts)

    def _fetch_url(self, url: str) -> str:
        """Fetch and format content from a specific URL."""
        try:
            page = self.searcher.fetch_page(url)
            return (
                f"## Content from: {url}\n"
                f"**Title:** {page.title}\n\n"
                f"{page.text[:5000]}"
            )
        except ConnectionError:
            return ""

    def _analyze_file(self, file_path: str) -> str:
        """Analyze a local file and format the results."""
        try:
            result = self.file_analyzer.analyze(file_path)
            parts = [
                f"## File Analysis: {result.file_path}",
                f"**Type:** {result.file_type} | **Rows:** {result.row_count} | "
                f"**Columns:** {result.column_count}\n",
                f"### Column Details\n{result.summary}\n",
                f"### Sample Data\n```\n{result.sample_data}\n```\n",
            ]
            if result.statistics:
                parts.append(f"### Statistics\n```\n{result.statistics}\n```\n")
            return "\n".join(parts)
        except (FileNotFoundError, ValueError) as e:
            return f"## File Error: {file_path}\n{e}"

    def _fetch_api(self, endpoint: str) -> str:
        """Fetch data from an API endpoint."""
        try:
            response = self.data_fetcher.get(endpoint)
            data_str = str(response.data)[:5000]
            return (
                f"## API Data: {endpoint}\n"
                f"**Status:** {response.status_code}\n\n"
                f"```json\n{data_str}\n```"
            )
        except ConnectionError as e:
            return f"## API Error: {endpoint}\n{e}"

    def _analyze(self, query: str, context: str, task_type: str) -> str:
        """Send gathered context to AI model for analysis."""
        if context:
            user_message = (
                f"Based on the following research data, provide a comprehensive "
                f"analysis for the query: **{query}**\n\n"
                f"---\n\n{context}\n\n---\n\n"
                f"Please provide:\n"
                f"1. Key findings and insights\n"
                f"2. Data-driven analysis\n"
                f"3. Market implications (if applicable)\n"
                f"4. Actionable recommendations\n"
                f"5. Limitations and areas for further research"
            )
        else:
            user_message = (
                f"Provide a comprehensive analysis and insights for: **{query}**\n\n"
                f"Include key findings, market context, and actionable recommendations."
            )

        self._conversation.append({"role": "user", "content": user_message})
        response = self.router.chat(
            messages=self._conversation,
            task_type=task_type,
            max_tokens=8192,
        )
        self._conversation.append({"role": "assistant", "content": response.content})
        return response.content

    def close(self):
        """Clean up resources."""
        self.searcher.close()
        self.data_fetcher.close()
