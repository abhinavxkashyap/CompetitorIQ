#!/usr/bin/env python3
"""
CompetitorIQ Agent — Main Orchestrator
=============================================
AI-powered marketing agent that analyses competitor content across
Instagram, LinkedIn, X, YouTube, and TikTok, then generates
hyper-personalised content strategies for 3minds Digital.

Usage:
    python agent.py           # Run full pipeline
    python agent.py --test    # Test Groq API connection
"""

import sys
import json
import os
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from dotenv import load_dotenv

load_dotenv()

from config import COMPETITORS, OUTPUT_DIR, OUTPUT_FILE
from brand_intel import fetch_brand_profile
from competitor_scraper import scrape_all_competitors
from llm_engine import run_analysis_pipeline, test_connection
from content_generator import structure_output, print_terminal_report

console = Console()


def print_banner():
    banner = r"""
   ____                            _   _ _             ___ ___
  / ___|___  _ __ ___  _ __   ___| |_(_) |_ ___  _ _|_ _/ _ \
 | |   / _ \| '_ ` _ \| '_ \ / _ \ __| | __/ _ \| '__| | | | |
 | |__| (_) | | | | | | |_) |  __/ |_| | || (_) | |  | | |_| |
  \____\___/|_| |_| |_| .__/ \___|\__|_|\__\___/|_| |___\__\_\
                       |_|
    """
    console.print(Panel.fit(
        f"[bold bright_cyan]{banner}[/bold bright_cyan]\n"
        "[dim]AI-Powered Competitor Analysis & Content Strategy Engine[/dim]\n"
        "[dim]Powered by Groq • LLaMA 3.3 70B Versatile[/dim]",
        border_style="bright_blue",
    ))


def run():
    """Execute the full CompetitorIQ pipeline."""
    print_banner()

    # ─── Step 1: Brand Intelligence ──────────────────────────
    console.print("\n[bold white]━━━ STEP 1/4 ━━━ Brand Intelligence[/bold white]")
    brand_profile = fetch_brand_profile()

    # ─── Step 2: Competitor Scraping ─────────────────────────
    console.print("\n[bold white]━━━ STEP 2/4 ━━━ Competitor Scraping[/bold white]")
    competitor_data = scrape_all_competitors(COMPETITORS)

    # ─── Step 3: AI Analysis ─────────────────────────────────
    console.print("\n[bold white]━━━ STEP 3/4 ━━━ AI Analysis Pipeline[/bold white]")
    analysis = run_analysis_pipeline(brand_profile, competitor_data)

    # ─── Step 4: Output & Report ─────────────────────────────
    console.print("\n[bold white]━━━ STEP 4/4 ━━━ Generating Output[/bold white]")

    # Structure the output
    output = structure_output(brand_profile, competitor_data, analysis)

    # Save to JSON
    output_dir = Path(OUTPUT_DIR)
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / OUTPUT_FILE

    with open(output_path, "w") as f:
        json.dump(output, f, indent=2, default=str)

    console.print(f"\n[bold green]✓ Full output saved to {output_path}[/bold green]")

    # Print terminal report
    print_terminal_report(output)

    console.print(Panel.fit(
        f"[bold green]✅ CompetitorIQ analysis complete![/bold green]\n\n"
        f"[dim]Output file:[/dim] {output_path}\n"
        f"[dim]Open dashboard/index.html to visualise results[/dim]\n"
        f"[dim]Competitors analysed:[/dim] {len(COMPETITORS)}\n"
        f"[dim]Content ideas generated:[/dim] {len(output.get('content_ideas', {}).get('content_ideas', []))}",
        border_style="green",
    ))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        console.print("[cyan]Testing Groq API connection...[/cyan]")
        test_connection()
        return

    try:
        run()
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
        sys.exit(1)
    except ValueError as e:
        console.print(f"\n[red]Configuration error: {e}[/red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        console.print("[dim]Run with --test to verify API connection[/dim]")
        raise


if __name__ == "__main__":
    main()
