import os
from notion_client import Client
from dotenv import load_dotenv

load_dotenv(".env")

NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")


def _chunk_text(text: str, size: int = 1900) -> list:
    """Split long text into chunks for Notion's block size limit."""
    text = str(text) if text else ""
    return [text[i:i+size] for i in range(0, len(text), size)] if text else [""]


def _heading(level: int, content: str) -> dict:
    """Generate a heading block (h1, h2, or h3)."""
    key = f"heading_{level}"
    return {
        "object": "block",
        "type": key,
        key: {"rich_text": [{"type": "text", "text": {"content": content}}]}
    }


def _paragraph(content: str) -> dict:
    """Generate a paragraph block."""
    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {"rich_text": [{"type": "text", "text": {"content": content[:2000]}}]}
    }


def _callout(content: str, emoji: str = "💡") -> dict:
    """Generate a callout block — used for scripts and key insights."""
    return {
        "object": "block",
        "type": "callout",
        "callout": {
            "rich_text": [{"type": "text", "text": {"content": content[:2000]}}],
            "icon": {"type": "emoji", "emoji": emoji}
        }
    }


def _quote(content: str) -> dict:
    """Generate a quote block — used for deep lessons and key lines."""
    return {
        "object": "block",
        "type": "quote",
        "quote": {"rich_text": [{"type": "text", "text": {"content": content[:2000]}}]}
    }


def _divider() -> dict:
    return {"object": "block", "type": "divider", "divider": {}}


def _code(content: str, language: str = "plain text") -> dict:
    """Generate a code block — used for email copy and scripts."""
    return {
        "object": "block",
        "type": "code",
        "code": {
            "rich_text": [{"type": "text", "text": {"content": content[:1900]}}],
            "language": language
        }
    }


def _section(heading: str, content: str, level: int = 2, use_callout: bool = False) -> list:
    """Build a heading + content block(s) for a section."""
    blocks = [_heading(level, heading)]
    if not content:
        return blocks
    chunks = _chunk_text(content)
    for chunk in chunks:
        if use_callout:
            blocks.append(_callout(chunk))
        else:
            blocks.append(_paragraph(chunk))
    return blocks


def _script_section(heading: str, script_data, is_short_form: bool = True) -> list:
    """Render a script (short-form or long-form) into beautifully formatted Notion blocks."""
    blocks = [_heading(2, heading)]

    if is_short_form:
        # short_form_script is a dict with formula, score, triggers, script
        if isinstance(script_data, dict):
            hook_formula = script_data.get("hook_formula_used", "")
            hook_score = script_data.get("hook_score", "")
            triggers = script_data.get("triggers_used", [])
            script = script_data.get("script", "")

            if hook_formula:
                blocks.append(_callout(f"🎣 Hook Formula: {hook_formula}\n📊 Hook Score: {hook_score}\n⚡ Triggers: {', '.join(triggers) if isinstance(triggers, list) else triggers}", "🎯"))

            if script:
                for chunk in _chunk_text(script):
                    blocks.append(_callout(chunk, "🎬"))
        elif isinstance(script_data, str):
            # Fallback: plain text script
            for chunk in _chunk_text(script_data):
                blocks.append(_callout(chunk, "🎬"))
    else:
        # long_form_script is a dict with sections
        if isinstance(script_data, dict):
            section_map = [
                ("🪝 HOOK (0-30s)", "hook", "🪝"),
                ("⚡ PROMISE & AGITATE", "promise_agitate", "⚡"),
                ("🏆 CREDIBILITY ANCHOR", "credibility_anchor", "🏆"),
                ("📚 CORE CONTENT", "core_content", "📚"),
                ("💎 DEEP LESSON", "deep_lesson", "💎"),
                ("🎯 CLOSE + CTA", "close_cta", "🎯"),
            ]
            for section_title, key, emoji in section_map:
                content = script_data.get(key, "")
                if content:
                    blocks.append(_heading(3, section_title))
                    for chunk in _chunk_text(content):
                        blocks.append(_callout(chunk, emoji))
        elif isinstance(script_data, str):
            for chunk in _chunk_text(script_data):
                blocks.append(_callout(chunk, "🎬"))

    return blocks


def _email_section(heading: str, email_data) -> list:
    """Render the magician outreach email."""
    blocks = [_heading(2, heading)]

    if isinstance(email_data, dict):
        subject = email_data.get("subject_line", "")
        body = email_data.get("body", "")
        if subject:
            blocks.append(_callout(f"Subject: {subject}", "✉️"))
        if body:
            for chunk in _chunk_text(body):
                blocks.append(_code(chunk))
    elif isinstance(email_data, str):
        for chunk in _chunk_text(email_data):
            blocks.append(_code(chunk))

    return blocks


def push_to_notion(video_title: str, url: str, drafts: dict):
    """
    Pushes complete content analysis and all scripts to Notion.
    Renders short-form scripts, long-form scripts, email drafts,
    and 3-act narratives as beautifully formatted Notion pages.
    """
    if not NOTION_API_KEY or not NOTION_DATABASE_ID:
        print("Notion API Key or Database ID not found. Skipping Notion push.")
        return

    print("Connecting to Notion API...")
    notion = Client(auth=NOTION_API_KEY)

    try:
        db = notion.databases.retrieve(database_id=NOTION_DATABASE_ID)
        existing_props = db.get("properties", {}).keys()
    except Exception as e:
        print(f"Failed to fetch database information: {e}")
        return

    def _prop(text):
        return {"rich_text": [{"type": "text", "text": {"content": (text or "")[:1900]}}]}

    pillar = drafts.get("pillar", "Uncategorized")
    big_picture_summary = drafts.get("big_picture_summary", "")
    chunks = drafts.get("chunks", [])

    # ─── Build Page Body ───────────────────────────────────────────────────────
    children = []

    # Pillar Foundation Heading
    children.append(_heading(1, f"🧱 FOUNDATION: {pillar}"))
    children.append(_divider())

    # Big Picture Summary
    if big_picture_summary:
        children.append(_heading(2, "🌍 BIG PICTURE SUMMARY"))
        children.append(_quote(big_picture_summary))
        children.append(_divider())

    # Process each chunk
    for i, chunk in enumerate(chunks, 1):
        title = chunk.get("title", f"Concept {i}")

        # Chunk heading
        children.append(_heading(1, f"🎯 {i}. {title}"))

        # Why Learn
        if chunk.get("why_learn"):
            children += _section("1️⃣ Why Am I Learning This? (Loss Aversion Frame)", chunk.get("why_learn"))

        # Global Connection
        if chunk.get("global_connection"):
            children += _section("2️⃣ Global Connection (Universal Principle)", chunk.get("global_connection"))

        # Parallel Story
        if chunk.get("parallel_story"):
            children.append(_heading(2, "📖 3️⃣ Parallel Story (Hook → Analogy → Principle → Story → Restate)"))
            for chunk_text in _chunk_text(chunk.get("parallel_story")):
                children.append(_quote(chunk_text))

        # Detailed Summary
        if chunk.get("detailed_summary"):
            children += _section("4️⃣ Detailed Summary", chunk.get("detailed_summary"))

        # ─── SHORT-FORM SCRIPT ────────────────────────────────────────────────
        children.append(_heading(2, "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"))
        
        short_form = chunk.get("short_form_script") or chunk.get("how_to_teach_script", "")
        if short_form:
            children += _script_section("🎬 SHORT-FORM SCRIPT (20-90s)", short_form, is_short_form=True)

        # ─── LONG-FORM SCRIPT ─────────────────────────────────────────────────
        long_form = chunk.get("long_form_script") or chunk.get("three_act_narrative", "")
        # Only render long-form section if long_form_script dict exists
        lf_data = chunk.get("long_form_script")
        if lf_data:
            children += _script_section("🎥 LONG-FORM DRAFT SCRIPT", lf_data, is_short_form=False)

        # ─── EMAIL ────────────────────────────────────────────────────────────
        email_data = chunk.get("magician_outreach")
        if email_data:
            children += _email_section("📧 MAGICIAN OUTREACH EMAIL", email_data)

        # ─── 3-ACT NARRATIVE ─────────────────────────────────────────────────
        three_act = chunk.get("three_act_narrative", "")
        if three_act:
            children.append(_heading(2, "🎭 3-ACT NARRATIVE (Lead Magnet / Community Post)"))
            for chunk_text in _chunk_text(three_act):
                children.append(_callout(chunk_text, "🎭"))

        children.append(_divider())

    # ─── Database Properties ──────────────────────────────────────────────────
    properties = {
        "Name": {"title": [{"text": {"content": video_title}}]}
    }

    if "URL" in existing_props:
        properties["URL"] = {"url": url}

    if "Pillar" in existing_props:
        properties["Pillar"] = _prop(pillar)
    elif "Text" in existing_props:
        properties["Text"] = _prop(pillar)

    for col in ["Messaging Context", "Teaching Context", "Short Form Draft", "Twitter Thread",
                "LinkedIn Post", "Instagram Caption", "Insta caption"]:
        if col in existing_props:
            properties[col] = _prop("")

    # ─── Push to Notion ───────────────────────────────────────────────────────
    # Notion has a 100 block limit per API call — chunk the children
    MAX_BLOCKS_PER_CALL = 95

    print("Creating new page in Notion...")
    try:
        new_page = notion.pages.create(
            parent={"database_id": NOTION_DATABASE_ID},
            properties=properties,
            children=children[:MAX_BLOCKS_PER_CALL]
        )
        page_id = new_page['id']
        print(f"Page created! ID: {page_id}")

        # Append remaining blocks in batches
        remaining = children[MAX_BLOCKS_PER_CALL:]
        batch_num = 2
        while remaining:
            batch = remaining[:MAX_BLOCKS_PER_CALL]
            remaining = remaining[MAX_BLOCKS_PER_CALL:]
            print(f"Appending block batch #{batch_num} ({len(batch)} blocks)...")
            try:
                notion.blocks.children.append(block_id=page_id, children=batch)
                batch_num += 1
            except Exception as e:
                print(f"Failed to append batch #{batch_num}: {e}")
                break

        print(f"✅ Successfully pushed to Notion! Page ID: {page_id}")
        return page_id

    except Exception as e:
        print(f"Failed to push to Notion: {e}")


if __name__ == "__main__":
    push_to_notion("Simplified Test Run", "https://youtube.com/test", {
        "pillar": "Mindset",
        "big_picture_summary": "This content teaches you how to break the pattern of overthinking and replace it with confident, decisive action — because every week you spend stuck in analysis costs you compounding opportunities.",
        "chunks": [
            {
                "title": "The Overthinking Trap",
                "why_learn": "You're losing 3-5 high-value opportunities every week by staying in research mode instead of action mode.",
                "global_connection": "Connects to the fundamental human bias of preferring the certainty of doing nothing over the uncertainty of trying something.",
                "parallel_story": "Hook: A marathon runner trains for 2 years and never enters a race. Therefore... they're not a runner. But you study every productivity hack and never ship anything. Therefore: you have a collection of hobbies, not a career.",
                "detailed_summary": "Overthinking is psychologically safe because inaction feels like avoiding failure. But it's actually the slowest path to failure.",
                "short_form_script": {
                    "hook_formula_used": "CONTRARIAN TRUTH",
                    "hook_score": "15/18",
                    "triggers_used": ["Loss Aversion", "Pattern Interrupt", "Identity Threat"],
                    "script": "[HOOK - 0-3s]\n[visual: creator looks directly into camera]\nSPOKEN: 'Research is just procrastination with better PR.'\n\n[AGITATE - 3-10s]\n[visual: text pops up — '3 opportunities per week']\nSPOKEN: 'Every week you're in planning mode, someone with half your knowledge is taking your market.'\n\n[TEACH - 10-60s]\n[visual: split screen — planner vs shipper]\nSPOKEN: 'Here are the 3 decisions that turn researchers into builders...'\n\n[PROOF - 60-75s]\nSPOKEN: 'When I shipped my first product without a logo, a business plan, or a team, it made $11,000 in 30 days.'\n\n[CLOSE - 75-90s]\nSPOKEN: 'Follow for the next framework and comment DONE if you're shipping this week.'"
                },
                "long_form_script": {
                    "hook": "I wasted 18 months building the perfect plan. Then one Tuesday I threw everything out and shipped a half-finished product. That month I made more than the entire 18 months before it. Here's what nobody tells you about preparation vs. momentum.",
                    "promise_agitate": "By the end of this video you won't just understand this principle — you'll have the 3 non-negotiable decisions that end the cycle. But first, let me show you exactly what staying in planning mode is actually costing you. [DOPAMINE SPIKE: the actual math of lost opportunity]",
                    "credibility_anchor": "In 2019, I had 47 notebooks of ideas and zero revenue. By 2021, I was generating $43K/month from a product I built in a weekend. The difference was one decision I almost didn't make.",
                    "core_content": "ACT 1 — The Ordinary World: You're smart. You're thorough. You have more research, frameworks, and notes than 99% of people. And you're also standing still.\n\nBut here's what that costs in real terms: [B-ROLL: calculation on screen]\n\nACT 2 — The Contrarian Take: We've been sold the lie that preparation and execution are sequential. They're not. They're simultaneous. Every expert you're studying shipped first and refined second.\n\nTherefore: The research phase never ends on its own. But it always ends the moment you ship.\n\nACT 3 — The Framework: The 3 decisions that end the loop:\n1. Set a ship date before you're ready\n2. Define 'ready' as: one person can pay for this today\n3. Treat every week of not shipping as a $2,000 cost\n\nACT 4 — The Proof: [B-ROLL: testimonial] Here's what happened when Marcus, a software developer with 2 years of 'prep work', applied decision 1...",
                    "deep_lesson": "The people winning in your space aren't smarter than you. They just decided that an imperfect something beats a perfect nothing. [PAUSE] Read that again.",
                    "close_cta": "If this changed how you see your preparation phase — subscribe because next week I'm going to show you the exact 48-hour ship protocol. And if you're shipping something this week, comment SHIPPING below. I'll personally reply to every single one."
                },
                "magician_outreach": {
                    "subject_line": "The reason your content isn't growing isn't what you think",
                    "body": "Hey [Name],\n\nI've watched 3 of your videos. Solid insight. Smart delivery.\n\nHere's what's holding back your growth: you're teaching people who already agree with you.\n\nThe creators exploding right now are saying things that make strangers stop scrolling and think 'wait, is that true?'\n\nI made one framework that shifts the angle of your content to reach Level 1-2 awareness audiences — the ones who've never heard of you.\n\nWant me to send it over?\n\n[Your Name]"
                },
                "three_act_narrative": "ACT I: Two years ago I had a Notion database with 847 content ideas. Zero followers. Every morning I'd open it, add three more ideas, feel productive, and close it. I told myself I wasn't ready. [EMOTION: anxious, overwhelmed, quietly ashamed]\n\nACT II: One Thursday I deleted the database. All of it. Typed a 3-line post on my phone and hit publish before I could edit it. It was rough. Grammatically inconsistent. Posted it anyway.\n\nACT III: That post got 140,000 views. 2,300 followers in a week. Someone DMed me asking to hire me. I was not ready. That was the point. [EMOTION: calm, almost amused, genuinely free]"
            }
        ]
    })
