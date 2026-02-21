#!/usr/bin/env python3
"""CLI entry point for the Research Agent."""

from __future__ import annotations

import argparse
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt

from agent.config import AgentConfig
from agent.core import ResearchAgent, ResearchTask

console = Console()


def print_banner():
    """Print the agent welcome banner."""
    banner = (
        "[bold cyan]Research Agent v0.1.0[/bold cyan]\n"
        "[dim]Market Research & Business Intelligence Assistant[/dim]\n"
        "[dim]Powered by OpenAI GPT + Anthropic Claude[/dim]"
    )
    console.print(Panel(banner, title="AI Research Agent", border_style="cyan"))
    console.print()
    console.print("[dim]Commands:[/dim]")
    console.print("  [bold]/research[/bold] <query>      — Run a full research task")
    console.print("  [bold]/analyze[/bold]  <file_path>  — Analyze a local data file")
    console.print("  [bold]/fetch[/bold]    <url>        — Fetch and summarize a URL")
    console.print("  [bold]/report[/bold]   <query>      — Generate a detailed report")
    console.print("  [bold]/help[/bold]                  — Show this help message")
    console.print("  [bold]/quit[/bold]                  — Exit the agent")
    console.print(
        "  [dim]Or just type a message for conversational analysis[/dim]"
    )
    console.print()


def handle_research(agent: ResearchAgent, query: str):
    """Handle a /research command."""
    with console.status("[bold green]Researching...", spinner="dots"):
        task = ResearchTask(query=query, task_type="research")
        report = agent.research(task)

    console.print()
    console.print(Markdown(report))
    console.print()
    console.print("[green]Report saved to ./reports/[/green]")


def handle_analyze(agent: ResearchAgent, file_path: str):
    """Handle an /analyze command."""
    with console.status("[bold green]Analyzing file...", spinner="dots"):
        task = ResearchTask(
            query=f"Analyze the data in {file_path}",
            task_type="analyze",
            file_paths=[file_path],
        )
        report = agent.research(task)

    console.print()
    console.print(Markdown(report))


def handle_fetch(agent: ResearchAgent, url: str):
    """Handle a /fetch command."""
    with console.status("[bold green]Fetching URL...", spinner="dots"):
        task = ResearchTask(
            query=f"Summarize and analyze the content from: {url}",
            task_type="summarize",
            sources=[url],
        )
        report = agent.research(task)

    console.print()
    console.print(Markdown(report))


def handle_report(agent: ResearchAgent, query: str):
    """Handle a /report command for detailed market reports."""
    with console.status(
        "[bold green]Generating detailed report...", spinner="dots"
    ):
        task = ResearchTask(query=query, task_type="report")
        report = agent.research(task)

    console.print()
    console.print(Markdown(report))
    console.print()
    console.print("[green]Report saved to ./reports/[/green]")


def handle_chat(agent: ResearchAgent, message: str):
    """Handle a conversational message."""
    with console.status("[bold green]Thinking...", spinner="dots"):
        response = agent.chat(message)

    console.print()
    console.print(Markdown(response))
    console.print()


def run_interactive(agent: ResearchAgent):
    """Run the agent in interactive mode."""
    print_banner()

    while True:
        try:
            user_input = Prompt.ask("[bold cyan]You[/bold cyan]")
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Goodbye![/dim]")
            break

        user_input = user_input.strip()
        if not user_input:
            continue

        if user_input in ("/quit", "/exit", "/q"):
            console.print("[dim]Goodbye![/dim]")
            break

        if user_input in ("/help", "/h"):
            print_banner()
            continue

        try:
            if user_input.startswith("/research "):
                handle_research(agent, user_input[10:].strip())
            elif user_input.startswith("/analyze "):
                handle_analyze(agent, user_input[9:].strip())
            elif user_input.startswith("/fetch "):
                handle_fetch(agent, user_input[7:].strip())
            elif user_input.startswith("/report "):
                handle_report(agent, user_input[8:].strip())
            else:
                handle_chat(agent, user_input)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")


def run_single(agent: ResearchAgent, query: str, task_type: str):
    """Run a single task and exit."""
    with console.status("[bold green]Working...", spinner="dots"):
        task = ResearchTask(query=query, task_type=task_type)
        report = agent.research(task)

    console.print(Markdown(report))


def main():
    parser = argparse.ArgumentParser(
        description="AI Research Agent for Market Analysis & Business Intelligence"
    )
    parser.add_argument(
        "query",
        nargs="?",
        help="Research query (omit for interactive mode)",
    )
    parser.add_argument(
        "--type",
        "-t",
        choices=["research", "analyze", "report", "summarize"],
        default="research",
        help="Task type (default: research)",
    )
    parser.add_argument(
        "--file",
        "-f",
        action="append",
        default=[],
        help="Local data file to analyze (can be repeated)",
    )
    parser.add_argument(
        "--url",
        "-u",
        action="append",
        default=[],
        help="URL to fetch and include (can be repeated)",
    )

    args = parser.parse_args()

    config = AgentConfig()
    agent = ResearchAgent(config)

    try:
        if args.query:
            task = ResearchTask(
                query=args.query,
                task_type=args.type,
                file_paths=args.file,
                sources=args.url,
            )
            with console.status("[bold green]Working...", spinner="dots"):
                report = agent.research(task)
            console.print(Markdown(report))
        else:
            run_interactive(agent)
    finally:
        agent.close()


if __name__ == "__main__":
    main()
