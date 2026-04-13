"""
CompetitorIQ Agent — Content Strategy Generator
Structures LLM output into actionable content calendar,
ready-to-post briefs, hashtag strategy, and execution checklist.
"""

import json
from datetime import datetime, timedelta, timezone
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown

from config import TOP_N_SUMMARY

console = Console()


def structure_output(brand_profile: dict, competitor_data: dict, analysis: dict) -> dict:
    """
    Take the full analysis pipeline output and structure it
    into the final deliverable JSON.
    """
    content_ideas = analysis.get("content_ideas", {})
    execution_plan = analysis.get("execution_plan", {})
    competitor_analysis = analysis.get("competitor_analysis", {})
    gap_analysis = analysis.get("gap_analysis", {})

    # Build final structured output
    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "brand_profile": {
            "name": brand_profile.get("name", ""),
            "website": brand_profile.get("website", ""),
            "description": brand_profile.get("description", ""),
            "content_pillars": brand_profile.get("content_pillars", []),
            "differentiators": brand_profile.get("differentiators", []),
            "brand_voice": brand_profile.get("brand_voice", ""),
        },
        "competitor_analysis": competitor_analysis,
        "gap_analysis": gap_analysis,
        "content_ideas": content_ideas,
        "execution_plan": execution_plan,
        "competitor_data_summary": _summarise_competitor_data(competitor_data),
        "metadata": analysis.get("metadata", {}),
    }

    return output


def _summarise_competitor_data(competitor_data: dict) -> dict:
    """Create a summary of scraped competitor data."""
    summary = {}
    for comp_name, platforms in competitor_data.items():
        platform_counts = {}
        total_posts = 0
        all_hashtags = set()
        for platform, posts in platforms.items():
            count = len(posts)
            platform_counts[platform] = count
            total_posts += count
            for post in posts:
                all_hashtags.update(post.get("hashtags", []))

        summary[comp_name] = {
            "total_posts_scraped": total_posts,
            "platforms": platform_counts,
            "unique_hashtags": list(all_hashtags)[:30],
        }
    return summary


def print_terminal_report(output: dict):
    """Print a beautifully formatted top-N report to the terminal."""

    # ─── Header ──────────────────────────────────────────────
    console.print()
    console.print(Panel.fit(
        "[bold white on blue]  🚀 CompetitorIQ — Content Strategy Report  [/bold white on blue]",
        border_style="bright_blue",
    ))
    console.print()

    # ─── Brand Summary ────────────────────────────────────────
    brand = output.get("brand_profile", {})
    console.print(Panel(
        f"[bold]{brand.get('name', 'Brand')}[/bold]\n"
        f"{brand.get('description', '')}\n\n"
        f"[dim]Pillars:[/dim] {', '.join(brand.get('content_pillars', []))}",
        title="🏢 Brand Profile",
        border_style="cyan",
    ))

    # ─── Competitor Insights ─────────────────────────────────
    comp_analysis = output.get("competitor_analysis", {})
    overview = comp_analysis.get("overview", "Analysis complete.")
    console.print(Panel(
        overview,
        title="📊 Competitive Landscape",
        border_style="yellow",
    ))

    # ─── Content Gaps ─────────────────────────────────────────
    gaps = output.get("gap_analysis", {})
    untapped = gaps.get("untapped_topics", [])
    if untapped:
        gap_table = Table(title="🕳️ Content Gaps & Opportunities", border_style="magenta")
        gap_table.add_column("Topic", style="bold")
        gap_table.add_column("Impact", style="green")
        gap_table.add_column("Platforms")
        for gap in untapped[:5]:
            if isinstance(gap, dict):
                gap_table.add_row(
                    gap.get("topic", ""),
                    gap.get("potential_impact", ""),
                    ", ".join(gap.get("platforms", [])),
                )
        console.print(gap_table)
        console.print()

    # ─── Top Content Ideas ────────────────────────────────────
    ideas = output.get("content_ideas", {})
    idea_list = ideas.get("content_ideas", [])
    if not idea_list and isinstance(ideas, list):
        idea_list = ideas

    if idea_list:
        console.print(f"[bold cyan]💡 Top {TOP_N_SUMMARY} Content Ideas[/bold cyan]\n")
        for i, idea in enumerate(idea_list[:TOP_N_SUMMARY], 1):
            if isinstance(idea, dict):
                score = idea.get("viral_potential_score", "?")
                score_color = "green" if isinstance(score, (int, float)) and score >= 8 else "yellow"

                console.print(Panel(
                    f"[bold]{idea.get('title', 'Untitled')}[/bold]\n\n"
                    f"[dim]Platform:[/dim] {idea.get('platform', '').upper()} • "
                    f"[dim]Format:[/dim] {idea.get('format', '')} • "
                    f"[{score_color}]Viral Score: {score}/10[/{score_color}]\n\n"
                    f"{idea.get('content_brief', '')}\n\n"
                    f"[dim]Caption:[/dim]\n{idea.get('ready_to_post_caption', '')}\n\n"
                    f"[dim]Hashtags:[/dim] {' '.join(idea.get('hashtags', [])[:10])}\n\n"
                    f"[dim]Best Time:[/dim] {idea.get('best_posting_time', '')}\n"
                    f"[dim]Why it trends:[/dim] {idea.get('why_it_will_trend', '')}",
                    title=f"[bold]#{i}[/bold]",
                    border_style="bright_green" if isinstance(score, (int, float)) and score >= 8 else "white",
                ))
        console.print()

    # ─── Execution Plan Summary ──────────────────────────────
    plan = output.get("execution_plan", {})
    exec_plan = plan.get("execution_plan", plan)

    if isinstance(exec_plan, dict):
        strategy = exec_plan.get("strategy_summary", "")
        if strategy:
            console.print(Panel(
                strategy,
                title="📋 Execution Strategy",
                border_style="green",
            ))

        # Hashtag strategy
        hashtags = exec_plan.get("hashtag_strategy", {})
        if hashtags:
            console.print("\n[bold cyan]#️⃣ Hashtag Strategy[/bold cyan]")
            for category, tags in hashtags.items():
                if isinstance(tags, list):
                    console.print(f"  [yellow]{category}:[/yellow] {' '.join(tags[:8])}")
                elif isinstance(tags, dict):
                    for sub_cat, sub_tags in tags.items():
                        if isinstance(sub_tags, list):
                            console.print(f"  [yellow]{sub_cat}:[/yellow] {' '.join(sub_tags[:8])}")

        # KPIs
        kpis = exec_plan.get("kpis", [])
        if kpis:
            kpi_table = Table(title="\n📈 Key Performance Indicators", border_style="blue")
            kpi_table.add_column("Metric", style="bold")
            kpi_table.add_column("Target", style="green")
            kpi_table.add_column("Measurement")
            for kpi in kpis[:6]:
                if isinstance(kpi, dict):
                    kpi_table.add_row(
                        kpi.get("metric", ""),
                        kpi.get("target", ""),
                        kpi.get("measurement", ""),
                    )
            console.print(kpi_table)

    # ─── Competitor Data Summary ─────────────────────────────
    comp_summary = output.get("competitor_data_summary", {})
    if comp_summary:
        summary_table = Table(title="\n🔍 Competitor Data Coverage", border_style="dim")
        summary_table.add_column("Competitor", style="bold")
        summary_table.add_column("Posts Scraped", justify="right")
        summary_table.add_column("Platforms")
        for name, data in comp_summary.items():
            platforms = ", ".join(
                f"{p}({c})" for p, c in data.get("platforms", {}).items() if c > 0
            )
            summary_table.add_row(
                name,
                str(data.get("total_posts_scraped", 0)),
                platforms,
            )
        console.print(summary_table)

    console.print(f"\n[dim]Generated at {output.get('generated_at', '')}[/dim]")
    console.print(f"[dim]Model: {output.get('metadata', {}).get('model', 'unknown')}[/dim]")
    console.print()
