"""
Command Line Interface for the Multi-Agent Research System using LangGraph.
"""

import sys
import os
import argparse
import warnings

# Suppress harmless third-party runtime warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.progress import Progress, SpinnerColumn, TextColumn

# Ensure src directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from research_system.graph import ResearchWorkflow

console = Console()

def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Deep Research System using LangGraph")
    parser.add_argument("--topic", type=str, help="Research topic or question")
    parser.add_argument("--revisions", type=int, default=3, help="Max reflection revisions")
    args = parser.parse_args()
    
    console.print(Panel.fit(
        "[bold cyan]Multi-Agent Research System[/bold cyan]\n"
        "[dim]Powered by LangGraph & Autonomous AI Agents[/dim]",
        border_style="cyan"
    ))
    
    topic = args.topic
    if not topic:
        topic = console.input("\n[bold yellow]Enter Research Topic or Query:[/bold yellow] ").strip()
        
    if not topic:
        console.print("[red]Topic cannot be empty. Exiting.[/red]")
        sys.exit(1)
        
    console.print(f"\n[bold green]Initiating Autonomous Research for:[/bold green] '{topic}'\n")
    
    workflow = ResearchWorkflow()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True
    ) as progress:
        task = progress.add_task("Executing LangGraph multi-agent workflow...", total=None)
        result = workflow.run(topic, max_revisions=args.revisions)
        progress.update(task, description="Workflow completed!")
        
    final_report = result.get("final_report") or result.get("draft_report", "")
    saved_paths = result.get("saved_paths", {})
    
    console.print("\n" + "="*80)
    console.print(Panel("[bold green]RESEARCH COMPLETE - FINAL REPORT[/bold green]", border_style="green"))
    console.print("="*80 + "\n")
    
    console.print(Markdown(final_report))
    
    if saved_paths.get("markdown_path"):
        console.print(f"\n[bold cyan]Saved Report to:[/bold cyan] [green]{saved_paths['markdown_path']}[/green]")
        
if __name__ == "__main__":
    main()
