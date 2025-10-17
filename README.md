# AI Travel Planner

A student-friendly AI Travel Planner that generates a day-by-day itinerary for any city using OpenRouter's OpenAI-compatible endpoint with the model `openai/gpt-oss-20b:free`.

## Features
- Flask web app with a modern, responsive UI
- Collects city, days, budget, and interests
- Calls OpenRouter (model: `openai/gpt-oss-20b:free`) to generate a detailed itinerary
- Loads API keys from `.env` using `python-dotenv`

## Project Structure
```
ai-travel-planner/
├── app.py
├── requirements.txt
├── README.md
├── .env               # not committed; sample below
├── templates/
│   └── index.html
└── static/
    └── style.css
```

## Prerequisites
- Python 3.9+
- An OpenRouter API key

## Get an OpenRouter API Key
1. Visit https://openrouter.ai/ and create an account.
2. Go to your dashboard and create a new API key.
3. Copy the key and add it to your `.env` file as `OPENROUTER_API_KEY`.

## Setup
1. Create and activate a virtual environment (recommended).
2. Install dependencies.
3. Create a `.env` with your keys.
4. Run the app.

### Example `.env` file
```
# OpenRouter
OPENROUTER_API_KEY=your_openrouter_api_key
SITE_URL=http://localhost:5000
SITE_NAME=AI Travel Planner

# Flask settings
FLASK_SECRET=change-this
FLASK_DEBUG=1
PORT=5000
```

## Run locally (Flask)
```
# 1) Create venv (optional but recommended)
python3 -m venv .venv
source .venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) Run
python app.py
# or
export FLASK_APP=app.py
flask run
```
Then open http://localhost:5000 in your browser.

## Run locally (Streamlit)
You can also use the Streamlit version (same functionality, quick to deploy):
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENROUTER_API_KEY=your_key_here  # or set in .env
streamlit run streamlit_app.py
```
App will open in your browser (default http://localhost:8501).

## Deploy to Render (Flask)
1. Push this project to GitHub.
2. On Render, create a new Web Service and connect the repo.
3. Environment: Python 3.x
4. Build Command:
```
pip install -r requirements.txt
```
5. Start Command:
```
python app.py
```
6. Add the environment variables in the Render dashboard:
    - `OPENROUTER_API_KEY` (required)
   - `FLASK_SECRET`, `FLASK_DEBUG=0`, `PORT=10000` (Render sets `$PORT` automatically; the app reads `PORT` if set.)

## Deploy to Streamlit Cloud
1. Push repo to GitHub.
2. Go to https://share.streamlit.io/
3. Select the repository and set the entrypoint to `streamlit_app.py`.
4. Add `OPENROUTER_API_KEY` in the app secrets (Settings → Secrets):
```
OPENROUTER_API_KEY="your_key_here"
SITE_URL="https://your-app.streamlit.app"
SITE_NAME="AI Travel Planner"
```
5. Deploy. Cloud build will use `requirements.txt` automatically.

### Streamlit Secrets vs .env
- Local development: use a `.env` file (NOT committed) for `OPENROUTER_API_KEY`.
- Streamlit Cloud: set secrets in the web UI (they map to environment variables). Do not upload `.env`.
- Optional local `/.streamlit/secrets.toml` can mirror production secrets (avoid committing).

### 401 / Authentication Troubleshooting
If you see: `Error code: 401 - {'error': {'message': 'User not found.', 'code': 401}}`

Checklist:
1. Confirm the key is in Streamlit Secrets exactly as: `OPENROUTER_API_KEY`
2. Remove extra spaces or quotes when pasting.
3. Generate a new key at https://openrouter.ai/ if unsure.
4. Ensure the model slug `openai/gpt-oss-20b:free` still appears in the OpenRouter model list.
5. If rate-limited, wait and retry.
6. Avoid committing or exposing the key publicly.

## Notes
- The app uses OpenRouter with `openai/gpt-oss-20b:free`. If `OPENROUTER_API_KEY` is missing, you'll see an error message.
- Streamlit version supports the same fields (people, pace, dietary, interests) and renders HTML output.
- The itinerary is formatted as returned by the model; the UI renders it within a styled card.

## License
This project is for educational purposes.
