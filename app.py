"""
AI Travel Planner - Flask app

Features:
- Form to collect city, days, budget, and interests
- Calls OpenRouter (OpenAI-compatible) model `openai/gpt-oss-20b:free` to generate a day-wise itinerary
- Renders result on the same page with basic formatting

Run:
    - python app.py
    - or use: FLASK_APP=app.py flask run
"""

import os
import textwrap
from typing import Optional

from flask import Flask, render_template, request, flash
from dotenv import load_dotenv
from openai import OpenAI


# Load environment variables from .env if present
load_dotenv()

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = os.getenv("FLASK_SECRET", "dev-secret-key")


# OpenRouter (OpenAI-compatible)
# PLACE YOUR OPENROUTER_API_KEY IN .env
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
SITE_URL = os.getenv("SITE_URL", "http://localhost:5000")
SITE_NAME = os.getenv("SITE_NAME", "AI Travel Planner")


def build_prompt(
    city: str,
    days: int,
    budget: str,
    interests: str,
    people: Optional[int] = None,
    pace: Optional[str] = None,
    dietary: Optional[str] = None,
) -> str:
    """Create a clear, structured prompt for the LLM with HTML output and a timeline."""
    interests_text = interests.strip() or "history, food, culture, hidden gems"
    budget_text = budget.strip() or "moderate"
    city_text = city.strip()
    people_text = people if (isinstance(people, int) and people > 0) else 1
    pace_text = (pace or "balanced").strip()
    dietary_text = (dietary or "none").strip()

    prompt = f"""
    You are a friendly, student-focused travel planner. Create a detailed, practical, day-wise itinerary.

    City: {city_text}
    Number of days: {days}
    People: {people_text}
    Budget level: {budget_text} (student-friendly)
    Interests: {interests_text}
    Travel pace: {pace_text}  (options: relaxed | balanced | packed)
    Dietary preferences: {dietary_text}

    Output must be valid, minimal HTML (no markdown asterisks):
    - Use <h2> and <strong> for headings (no leading * characters anywhere).
    - Include a short <section> overview.
    - Include a <section> "Trip Summary" with a small <ul> or <table> (City, Days, People, Budget, Pace, Interests, Dietary).
    - Include a <section> "Day-by-Day Timeline" with a table for each day (Day N). For each row include:
        • Time range (e.g., 09:00–10:30)
        • Activity (place name in <strong>)
        • Area / Neighborhood
        • Food stop (what and where) if relevant
        • Transit note (metro station/bus/walk)
        • Approx student cost (local currency)
    - Include a <section> "Food & Transit Tips" with a compact table of 4–6 recommended spots (Where, What to eat, Cost, Transit tip).
    - End with a <section> "Safety & Money-Saving Tips" containing 3 concise tips.
    - Keep it concise but specific. Prefer bullet tables and short lines.
    - Ensure headings are bold (use <strong> inside <h2> if needed) and there are no asterisks used for bullets.
    - Do not include outer <html>/<body> tags; return only the inner HTML for rendering.
    """
    return textwrap.dedent(prompt).strip()


def call_openrouter(prompt: str, model: Optional[str] = None) -> str:
    """Call OpenRouter using the OpenAI Python client and return text."""
    if not OPENROUTER_API_KEY:
        raise RuntimeError("Missing OPENROUTER_API_KEY. Add it to .env.")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=OPENROUTER_API_KEY,
    )
    completion = client.chat.completions.create(
        extra_headers={
            "HTTP-Referer": SITE_URL,  # Optional. Site URL for rankings on openrouter.ai.
            "X-Title": SITE_NAME,      # Optional. Site title for rankings on openrouter.ai.
        },
        extra_body={},
        model=model or "openai/gpt-oss-20b:free",
        messages=[
            {"role": "user", "content": prompt}
        ],
    )
    content = completion.choices[0].message.content if completion.choices else ""
    content = (content or "").strip()
    if not content:
        raise RuntimeError("OpenRouter response had no message content.")
    return content


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", result=None, provider=None)


@app.route("/generate", methods=["POST"])
def generate():
    city = (request.form.get("city") or "").strip()
    days_raw = (request.form.get("days") or "").strip()
    budget = (request.form.get("budget") or "").strip()
    interests = (request.form.get("interests") or "").strip()
    people_raw = (request.form.get("people") or "").strip()
    pace = (request.form.get("pace") or "").strip()
    dietary = (request.form.get("dietary") or "").strip()

    # Basic validation
    if not city:
        flash("Please enter a city.")
        return render_template("index.html", result=None, provider=None)

    try:
        days = max(1, int(days_raw))
    except ValueError:
        days = 3  # sensible default
    try:
        people = max(1, int(people_raw)) if people_raw else 1
    except ValueError:
        people = 1

    prompt = build_prompt(city, days, budget, interests, people=people, pace=pace, dietary=dietary)

    # Provider: OpenRouter (gpt-oss-20b)
    result_text = None
    provider = None
    try:
        if OPENROUTER_API_KEY:
            result_text = call_openrouter(prompt, model="openai/gpt-oss-20b:free")
            provider = "OpenRouter (openai/gpt-oss-20b:free)"
        else:
            flash("No API key found. Add OPENROUTER_API_KEY to your .env file.")
            return render_template("index.html", result=None, provider=None)
    except Exception as e:
        flash(str(e))
        return render_template("index.html", result=None, provider=None)

    return render_template("index.html", result=result_text, provider=provider)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "1") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
