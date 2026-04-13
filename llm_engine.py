"""
CompetitorIQ Agent — Groq LLM Analysis Engine
Multi-stage prompt chain for competitor analysis and content ideation.
Uses llama-3.3-70b-versatile via Groq API.
"""

import os
import json
from groq import Groq
from rich.console import Console
from dotenv import load_dotenv

from config import GROQ_MODEL, GROQ_TEMPERATURE, GROQ_MAX_TOKENS, NUM_CONTENT_IDEAS
from utils import truncate_text, now_iso

load_dotenv()
console = Console()


def _get_client() -> Groq:
    """Initialise the Groq client."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError(
            "GROQ_API_KEY not set. Copy .env.example to .env and add your key."
        )
    return Groq(api_key=api_key)


def _call_llm(client: Groq, system_prompt: str, user_prompt: str, temperature: float = None) -> str:
    """Make a single LLM call."""
    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature or GROQ_TEMPERATURE,
            max_tokens=GROQ_MAX_TOKENS,
        )
        return response.choices[0].message.content
    except Exception as e:
        console.print(f"  [red]✗ LLM call failed: {e}[/red]")
        return ""


def _build_brand_context(brand_profile: dict) -> str:
    """Build the system-level brand context for all prompts."""
    return f"""You are CompetitorIQ, an elite AI marketing strategist working for {brand_profile['name']}.

BRAND PROFILE:
- Name: {brand_profile['name']}
- Description: {brand_profile['description']}
- Website: {brand_profile['website']}
- Sub-brands: {json.dumps(brand_profile.get('sub_brands', {}), indent=2)}
- Services: {', '.join(brand_profile.get('services', [])[:15])}
- Brand Voice: {brand_profile.get('brand_voice', '')}
- Target Audience: {brand_profile.get('target_audience', '')}
- Content Pillars: {', '.join(brand_profile.get('content_pillars', []))}
- Differentiators: {', '.join(brand_profile.get('differentiators', []))}

Your job is to analyse competitor data and generate content strategies that will:
1. Outperform competitors in engagement and reach
2. Position {brand_profile['name']} as the undisputed thought leader
3. Be hyper-personalised to the brand's strengths and audience
4. Create trending, viral-potential content ideas
5. Fill content gaps that competitors are missing

Always respond with valid JSON when asked for structured output."""


def _format_competitor_data(competitor_data: dict) -> str:
    """Format competitor posts into a concise prompt."""
    lines = []
    for comp_name, platforms in competitor_data.items():
        lines.append(f"\n## {comp_name}")
        for platform, posts in platforms.items():
            if posts:
                lines.append(f"\n### {platform.upper()} ({len(posts)} posts)")
                for post in posts[:8]:  # Limit to avoid token overflow
                    content = truncate_text(post.get("content", ""), 300)
                    hashtags = ", ".join(post.get("hashtags", [])[:8])
                    engagement = post.get("engagement", {})
                    lines.append(
                        f"- [{post.get('media_type', 'text')}] {content}"
                    )
                    if hashtags:
                        lines.append(f"  Hashtags: {hashtags}")
                    if any(v for v in engagement.values() if v):
                        lines.append(f"  Engagement: {engagement}")
    return "\n".join(lines)


# ─── Stage 1: Competitor Analysis ────────────────────────────────────

def analyse_competitors(client: Groq, brand_context: str, competitor_data: dict) -> str:
    """Stage 1: Deep competitor content analysis."""
    console.print("  [cyan]Stage 1/4:[/cyan] Analysing competitor content patterns...")

    formatted_data = _format_competitor_data(competitor_data)

    user_prompt = f"""Analyse the following competitor content data and provide a comprehensive competitive analysis.

COMPETITOR DATA:
{formatted_data}

Respond with a JSON object containing:
{{
    "overview": "Executive summary of the competitive landscape",
    "competitor_profiles": [
        {{
            "name": "competitor name",
            "strengths": ["list of content strengths"],
            "weaknesses": ["list of content weaknesses"],
            "content_themes": ["recurring themes"],
            "posting_patterns": "description of posting frequency/timing",
            "top_performing_formats": ["content formats that work best"],
            "hashtag_strategy": ["key hashtags they use"],
            "engagement_insights": "what drives their engagement"
        }}
    ],
    "industry_trends": ["trending topics across all competitors"],
    "common_hashtags": ["most used hashtags across competitors"],
    "content_gaps": ["topics/formats none of the competitors are covering well"]
}}"""

    result = _call_llm(client, brand_context, user_prompt, temperature=0.5)
    console.print("  [green]✓ Competitor analysis complete[/green]")
    return result


# ─── Stage 2: Gap Analysis ───────────────────────────────────────────

def identify_gaps(client: Groq, brand_context: str, competitor_analysis: str) -> str:
    """Stage 2: Identify content gaps and opportunities."""
    console.print("  [cyan]Stage 2/4:[/cyan] Identifying content gaps & opportunities...")

    user_prompt = f"""Based on this competitor analysis, identify specific content gaps and opportunities for our brand.

COMPETITOR ANALYSIS:
{competitor_analysis}

Respond with a JSON object:
{{
    "untapped_topics": [
        {{
            "topic": "description",
            "why_it_matters": "explanation",
            "platforms": ["best platforms for this"],
            "difficulty": "easy/medium/hard",
            "potential_impact": "high/medium/low"
        }}
    ],
    "underserved_formats": [
        {{
            "format": "e.g. carousel infographics, short-form video",
            "platform": "best platform",
            "why_competitors_miss_it": "explanation"
        }}
    ],
    "timing_opportunities": [
        {{
            "window": "e.g. weekday mornings, weekend evenings",
            "reason": "why this timing is an opportunity"
        }}
    ],
    "audience_segments_ignored": [
        {{
            "segment": "description",
            "content_angle": "how to reach them"
        }}
    ],
    "hashtag_opportunities": ["underused but relevant hashtags"]
}}"""

    result = _call_llm(client, brand_context, user_prompt, temperature=0.6)
    console.print("  [green]✓ Gap analysis complete[/green]")
    return result


# ─── Stage 3: Content Ideation ───────────────────────────────────────

def generate_content_ideas(
    client: Groq,
    brand_context: str,
    competitor_analysis: str,
    gap_analysis: str,
) -> str:
    """Stage 3: Generate hyper-personalised content ideas."""
    console.print(f"  [cyan]Stage 3/4:[/cyan] Generating {NUM_CONTENT_IDEAS} hyper-personalised content ideas...")

    user_prompt = f"""Based on the competitor analysis and gap analysis below, generate exactly {NUM_CONTENT_IDEAS} hyper-personalised content ideas that will outperform competitors and trend on social media.

COMPETITOR ANALYSIS:
{truncate_text(competitor_analysis, 3000)}

GAP ANALYSIS:
{truncate_text(gap_analysis, 3000)}

For each idea, provide platform-specific formatting. Generate a MIX across platforms (Instagram, LinkedIn, X/Twitter, YouTube, TikTok).

Respond with a JSON object:
{{
    "content_ideas": [
        {{
            "id": 1,
            "title": "catchy title",
            "platform": "instagram|linkedin|twitter|youtube|tiktok",
            "format": "carousel|reel|story|post|thread|article|short-form|long-form",
            "content_brief": "detailed content brief (2-3 sentences)",
            "ready_to_post_caption": "complete caption ready to copy-paste with emojis and CTA",
            "hashtags": ["#hashtag1", "#hashtag2", "...up to 15 hashtags"],
            "visual_direction": "description of visuals/design needed",
            "cta": "specific call to action",
            "best_posting_time": "day and time recommendation",
            "viral_potential_score": 8,
            "why_it_will_trend": "explanation of trend potential",
            "competitor_gap_it_fills": "which gap from the analysis this fills",
            "estimated_engagement": "expected engagement range"
        }}
    ]
}}

REQUIREMENTS:
- Each idea must be SPECIFIC and ACTIONABLE, not generic
- Captions should be ready to post with proper formatting
- Hashtags should mix trending, industry, and branded tags
- At least 3 ideas per major platform (Instagram, LinkedIn, X)
- At least 2 ideas for YouTube and TikTok
- Include ideas for all content pillars of the brand
- Viral potential scores should be realistic (6-10)"""

    result = _call_llm(client, brand_context, user_prompt, temperature=0.8)
    console.print("  [green]✓ Content ideas generated[/green]")
    return result


# ─── Stage 4: Execution Plan ────────────────────────────────────────

def create_execution_plan(
    client: Groq,
    brand_context: str,
    content_ideas: str,
) -> str:
    """Stage 4: Build a detailed week-by-week execution plan."""
    console.print("  [cyan]Stage 4/4:[/cyan] Building execution plan & content calendar...")

    user_prompt = f"""Based on these content ideas, create a detailed 4-week execution plan with a day-by-day content calendar.

CONTENT IDEAS:
{truncate_text(content_ideas, 4000)}

Respond with a JSON object:
{{
    "execution_plan": {{
        "strategy_summary": "2-3 sentence strategy overview",
        "weekly_calendar": [
            {{
                "week": 1,
                "theme": "weekly theme",
                "posts": [
                    {{
                        "day": "Monday",
                        "platform": "instagram",
                        "content_idea_id": 1,
                        "posting_time": "10:00 AM IST",
                        "action_items": ["step 1", "step 2"],
                        "assets_needed": ["what to create/design"],
                        "status": "planned"
                    }}
                ]
            }}
        ],
        "hashtag_strategy": {{
            "branded": ["#3mindsDigital", "#WeAre3minds"],
            "industry": ["#DigitalMarketing", "#B2BMarketing"],
            "trending": ["current trending tags"],
            "engagement": ["#MarketingTips", "#GrowthHacking"],
            "platform_specific": {{
                "instagram": ["IG-specific tags"],
                "linkedin": ["LinkedIn-specific tags"],
                "twitter": ["X-specific tags"]
            }}
        }},
        "kpis": [
            {{
                "metric": "metric name",
                "target": "specific target",
                "measurement": "how to measure"
            }}
        ],
        "tools_needed": ["Canva", "CapCut", "etc."],
        "team_assignments": "suggested team structure/roles"
    }}
}}"""

    result = _call_llm(client, brand_context, user_prompt, temperature=0.6)
    console.print("  [green]✓ Execution plan created[/green]")
    return result


# ─── Parse JSON safely ──────────────────────────────────────────────

def _safe_parse_json(text: str) -> dict:
    """Attempt to parse JSON from LLM output, handling code fences."""
    if not text:
        return {}

    # Strip markdown code fences
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Try to find JSON object in text
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                return json.loads(text[start:end])
            except json.JSONDecodeError:
                pass
        return {"raw_output": text}


# ─── Master Pipeline ────────────────────────────────────────────────

def run_analysis_pipeline(brand_profile: dict, competitor_data: dict) -> dict:
    """
    Run the full 4-stage LLM analysis pipeline.

    Returns a structured dict with all analysis results.
    """
    console.print("\n[bold cyan]🧠 Starting AI analysis pipeline (Groq + LLaMA 3.3 70B)...[/bold cyan]\n")

    client = _get_client()
    brand_context = _build_brand_context(brand_profile)

    # Stage 1: Competitor Analysis
    raw_analysis = analyse_competitors(client, brand_context, competitor_data)
    competitor_analysis = _safe_parse_json(raw_analysis)

    # Stage 2: Gap Analysis
    raw_gaps = identify_gaps(client, brand_context, raw_analysis)
    gap_analysis = _safe_parse_json(raw_gaps)

    # Stage 3: Content Ideation
    raw_ideas = generate_content_ideas(client, brand_context, raw_analysis, raw_gaps)
    content_ideas = _safe_parse_json(raw_ideas)

    # Stage 4: Execution Plan
    raw_plan = create_execution_plan(client, brand_context, raw_ideas)
    execution_plan = _safe_parse_json(raw_plan)

    console.print("\n[bold green]✓ AI analysis pipeline complete![/bold green]")

    return {
        "competitor_analysis": competitor_analysis,
        "gap_analysis": gap_analysis,
        "content_ideas": content_ideas,
        "execution_plan": execution_plan,
        "metadata": {
            "model": GROQ_MODEL,
            "generated_at": now_iso(),
            "num_ideas_requested": NUM_CONTENT_IDEAS,
        },
    }


def test_connection():
    """Test Groq API connectivity."""
    client = _get_client()
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": "Say 'CompetitorIQ is online' in exactly those words."}],
        temperature=0.1,
        max_tokens=20,
    )
    result = response.choices[0].message.content
    console.print(f"[green]✓ Groq API connected: {result}[/green]")
    return result
