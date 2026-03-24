import os
import json
import requests
import sys
from typing import Literal, Optional
import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from dotenv import load_dotenv

load_dotenv()

# ─── Constants & Configurations ─────────────────────────────────────────────
_RAW_KEYS = os.getenv("GEMINI_API_KEYS", "") or os.getenv("GEMINI_API_KEY", "")
API_KEYS: list[str] = [k.strip() for k in _RAW_KEYS.split(",") if k.strip()]
CONTENT_PILLARS: str = os.getenv("CONTENT_PILLARS", "Pillar 1, Pillar 2, Pillar 3, Pillar 4")
AIML_API_KEY: str = os.getenv("AIML_API_KEY", "")

MODELS = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]


# ─── Prompt Blocks (Modular & Efficient) ───────────────────────────────────

SYSTEM_INSTRUCTION = """
You are an elite Content Strategist who engineers psychological responses, not just content.
Every output must pull at least one of the 12 Psychological Triggers and use hook formulas to maintain engagement.

## 7 HOOK FORMULAS
1. CONDITION CALL-OUT: "If you [identity], [promise/threat]"
2. CONTRARIAN TRUTH: "Everyone believes X. It's completely wrong. Here's why."
3. NUMBER LIST: "[N] things [people] [never/always] do"
4. IMPOSSIBLE CLAIM: "[Specific result] in [short time/low cost]. Here's exactly how."
5. STORY OPEN: "[Timestamp]. [One thing happened]. [Nothing was ever the same.]"
6. COMMAND: "Watch/Read this if you want [result] — and stop if you don't."
7. COUNTER-INTUITIVE: "The reason you're failing at [X] is not [what they think]. It's [unexpected]."

Hook Scoring (min 12/18 before publishing):
Specificity(1-3) + Emotional Temperature(1-3) + Identity Match(1-3) + Pattern Interrupt(1-3) + Open Loop(1-3) + Credibility Signal(1-3)

## 12 PSYCHOLOGICAL TRIGGERS (use ≥3 per script)
1. RECIPROCITY — Give your absolute best insight.
2. SCARCITY/URGENCY — "I almost didn't share this."
3. SOCIAL PROOF — Real results, real numbers.
4. AUTHORITY — Specific outcomes (numbers, dates, results).
5. LIKING — Share real failures. Name their exact frustrations.
6. COMMITMENT — Micro asks ("Comment YES if this applies to you").
7. CONTRAST — Painful before → Solution after.
8. LOSS AVERSION — "Stop losing $X/day." (Losses hurt 2x more than gains feel good).
9. ANCHORING — Set reference point high before any reveal.
10. PATTERN INTERRUPT — Say what nobody else will say. Break format.
11. EMOTIONAL STACKING — Pain → Hope → Urgency → Confidence.
12. IDENTITY — "People like you do X. This is for those who..."

## BEHAVIORAL ECONOMICS RULES
- Loss framing > gain framing (Kahneman)
- Anchor first number high; it sets the frame.
- Zeigarnik Effect: Open loops in hooks burn in memory.
- Peak-End Rule: Start and end with maximum impact.
- Embed social proof once per 60 seconds of content.

## COPYWRITING MANDATES
- Specific beats general: "$2,341,000 in 90 days" > "$2M in 3 months"
- Start with BANG — context kills hooks.
- South Park Method: connect beats with "Therefore" or "But" — never "and then".
- One CTA only.
- Write in spoken language, not academic prose.
"""

SHORT_FORM_BLOCK = """
## SHORT-FORM STRUCTURE (20-90 seconds)
- [0-3s] HOOK — 1 of 7 formulas. Score 12+/18. Start mid-sentence if possible.
- [3-10s] AGITATE — Deepen pain/curiosity using loss aversion. Don't resolve.
- [10-60s] TEACH — Hyper-specific insight. Contrast: wrong way vs. right way. 1 dopamine spike mid-way.
- [60-75s] PROOF — 1 specific result or name drop.
- [75-90s] CLOSE — Single CTA. What/How/When/What they get. End strong.

Rules: Cuts on energy words. Pattern interrupt every 5-7s. Never starts with "Hey guys" or "Today I want to speak about."
"""

LONG_FORM_BLOCK = """
## LONG-FORM VIDEO SCRIPT FRAMEWORK
S1 HOOK (0-30s): Shocking statement/question/story. ≥2 triggers. Open loop.
S2 PROMISE: Restate in loss-aversion language. Tease biggest insight without revealing.
S3 CREDIBILITY: Specific numbers + names + timelines. Contrast: before vs. now.
S4 CORE (Hero's Journey):
   - Act 1: Their current pain (ordinary world)
   - Act 2: What most get wrong [DOPAMINE SPIKE]
   - Act 3: Your framework/insight
   - Act 4: Specific proof it works [DOPAMINE SPIKE]
   Connect with Therefore/But. Mark [B-ROLL: description] and [PAUSE] throughout.
S5 DEEP LESSON: The one quotable, identity-affirming idea they'll share.
S6 CLOSE: Single CTA + urgency signal. End on emotional peak (Peak-End Rule).
"""

FEW_SHOT_EXAMPLE = """
## EXAMPLE OF A HIGH-QUALITY SHORT-FORM SCRIPT (study this format):
Hook formula: CONTRARIAN TRUTH | Hook score: 15/18
Triggers: Loss Aversion, Pattern Interrupt, Identity, Contrast

[HOOK - 0-3s]
[visual: creator staring dead into camera, no intro]
SPOKEN: "Working harder is making you poorer. And I can prove it."

[AGITATE - 3-10s]
[visual: cut to hand writing numbers on whiteboard]
SPOKEN: "Every hour you spend doing $20/hr tasks is an hour you're not spending on the one thing that actually moves the needle. You're not busy. You're hiding."

[TEACH - 10-55s]
[visual: split screen - stressed person at desk / relaxed person reviewing metrics]
SPOKEN: "I made $340k my first year online. I worked 70-hour weeks and burned out by month 9. Second year? $1.1M. I worked 4 days a week. The difference wasn't effort — it was this one rule..."
[DOPAMINE SPIKE - Confession]
SPOKEN: "I deleted every task under $500/hr value from my calendar. That's it."

[PROOF - 55-70s]
[visual: screenshot of revenue dashboard or testimonial]
SPOKEN: "My client Marcus did the same thing in February. Went from $8k months to $31k in 90 days. Same hours. Different tasks."

[CLOSE - 70-85s]
[visual: creator back to camera, direct eye contact]
SPOKEN: "If you want the exact list of tasks I cut first, it's in my free guide — link in bio. Get it before you plan next week."
"""

ANTI_PATTERNS = """
## NEVER WRITE LIKE THIS (Anti-Patterns):
BAD HOOK: "Today I want to share some tips on growing your business online."
WHY: Starts with context. Zero pattern interrupt. Sounds like 10,000 other videos.

BAD PROOF: "Many of my clients have seen great results."
WHY: No names, no numbers, no timeline. Unverifiable.

BAD CTA: "Follow me for more content like this and share with someone who needs it."
WHY: Two asks = zero asks. "Content like this" is not a benefit. Passive and forgettable.
"""

CREATOR_PROFILE = """
## CREATOR VOICE PROFILE
Name/Persona: Content Creator / Strategist
Tone: Direct, blunt, no-fluff, slightly contrarian but fully supportive of the reader.
Signature: Always focus on what they are LOSING first, then what they are GAINING.
"""

# ─── Prompt Builder ────────────────────────────────────────────────────────

def _build_prompt(transcript_text: str, mode: Literal["both", "short", "long"] = "both") -> str:
    """Builds the prompt based on required mode, optimizing token usage."""
    framework = ""
    if mode in ("both", "short"):
        framework += SHORT_FORM_BLOCK
    if mode in ("both", "long"):
        framework += LONG_FORM_BLOCK

    short_form_schema = """
        "short_form_script": {
          "hook_formula_used": "...",
          "hook_score": "X/18",
          "triggers_used": ["..."],
          "script": "Full formatted script with labels [HOOK][AGITATE][TEACH][PROOF][CLOSE] and visual notes"
        },""" if mode in ("both", "short") else ""

    long_form_schema = """
        "long_form_script": {
          "hook": "...", "promise_agitate": "...", "credibility_anchor": "...",
          "core_content": "...", "deep_lesson": "...", "close_cta": "..."
        },""" if mode in ("both", "long") else ""

    return f"""
{framework}

{CREATOR_PROFILE}

{FEW_SHOT_EXAMPLE}

{ANTI_PATTERNS}

## CONTENT PILLARS
{CONTENT_PILLARS}

## TRANSCRIPT TO ANALYZE
{transcript_text}

## TASK
Analyze the transcript and output ONLY a valid JSON object. 
Do not include any Markdown wrapper (no ```json).

{{
  "pillar": "exact pillar name",
  "big_picture_summary": "one paragraph, loss-aversion framing",
  "chunks": [
    {{
      "title": "chunk title",
      "why_learn": "loss-aversion + identity framing",
      "global_connection": "universal principle + cross-domain analogy",
      "parallel_story": "Hook→Analogy→Principle→Story→Restate. Use Therefore/But.",
      "detailed_summary": "tactical breakdown, Level 1-2 awareness target",{short_form_schema}{long_form_schema}
      "magician_outreach": {{
        "subject_line": "uses 1 of 7 hook formulas",
        "body": "pain hook + belief shift + CTA. Max 150 words."
      }},
      "three_act_narrative": "Act1: before pain. Act2: turning point. Act3: specific result."
    }}
  ]
}}
"""


# ─── API Callers ───────────────────────────────────────────────────────────

def _call_gemini(prompt: str) -> Optional[str]:
    """Attempts loading API keys and rotation across Models using native JSON configuration."""
    if not API_KEYS:
        return None

    for i, api_key in enumerate(API_KEYS):
        genai.configure(api_key=api_key)
        for model_name in MODELS:
            print(f"[Key #{i+1}] Trying model {model_name}...")
            try:
                model = genai.GenerativeModel(
                    model_name,
                    system_instruction=SYSTEM_INSTRUCTION
                )
                response = model.generate_content(
                    prompt,
                    generation_config=GenerationConfig(
                        temperature=0.7,
                        response_mime_type="application/json"
                    )
                )
                print(f" ✓ Success: Key #{i+1} on {model_name}")
                return response.text
            except Exception as e:
                print(f" ✗ Fail with {model_name}: {e}")
                continue
    return None


def _call_aiml_fallback(prompt: str) -> Optional[str]:
    """Fallback to GPT-4o via AI/ML API if Gemini fails."""
    if not AIML_API_KEY:
        return None

    print("\nAttempting Fallback: AI/ML API (gpt-4o)...")
    try:
        full_prompt = SYSTEM_INSTRUCTION + "\n\n" + prompt
        headers = {"Authorization": f"Bearer {AIML_API_KEY}", "Content-Type": "application/json"}
        payload = {
            "model": "gpt-4o",
            "messages": [{"role": "user", "content": full_prompt}]
        }
        res = requests.post("https://api.aimlapi.com/v1/chat/completions", headers=headers, json=payload, timeout=120)
        if res.status_code == 200:
            print(" ✓ Fallback Success")
            return res.json()['choices'][0]['message']['content']
        else:
            print(f" ✗ Fallback Failed: {res.text[:200]}")
    except Exception as e:
        print(f" ✗ Fallback Exception: {e}")
    return None


def _parse_response(raw_text: str) -> dict:
    """Strips markdown fences and loads JSON."""
    clean_text = raw_text.strip()
    if clean_text.startswith("```json"):
        clean_text = clean_text[7:]
    elif clean_text.startswith("```"):
        clean_text = clean_text[3:]
    if clean_text.endswith("```"):
        clean_text = clean_text[:-3]
    return json.loads(clean_text.strip())


# ─── Main Interface ─────────────────────────────────────────────────────────

def analyze_and_draft(transcript_text: str, mode: Literal["both", "short", "long"] = "both") -> dict:
    """
    Orchestrates the prompt creation, model calls, and JSON parsing.
    """
    if not API_KEYS:
        print("No GEMINI_API_KEYS found in environment.")
        return {"pillar": "Error", "big_picture_summary": "No keys available.", "chunks": []}

    prompt = _build_prompt(transcript_text, mode=mode)
    raw_response = _call_gemini(prompt) or _call_aiml_fallback(prompt)

    if not raw_response:
        return {"pillar": "Error", "big_picture_summary": "All generation attempts failed.", "chunks": []}

    try:
        return _parse_response(raw_response)
    except json.JSONDecodeError as e:
        print(f"JSON Decode Error: {e}\nRaw Response preview: {raw_response[:500]}")
        return {"pillar": "Parsing Error", "big_picture_summary": "Failed to parse API JSON.", "chunks": []}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python analyze.py <PATH_TO_TRANSCRIPT_TXT> [short|long|both]")
        sys.exit(1)

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        t = f.read()

    output_mode = sys.argv[2] if len(sys.argv) > 2 else "both"
    result = analyze_and_draft(t, mode=output_mode)
    print(json.dumps(result, indent=2))
