# CreatorSEO

CreatorSEO is a web-based AI content and SEO toolkit for creators, built with Python, Flask and the OpenRouter API. It generates captions, hooks, video titles, hashtags and full video scripts from a single topic, and includes a conversational assistant ("CreateSEO Assistant") for content strategy questions. Every generated result is saved to a per-user history, and any result can be saved to a favorites list.

**Live demo:** https://creatorai-toolkit.onrender.com

---

## Problem Statement

Content creators have to publish constantly across YouTube, Instagram and TikTok. Before they can record anything, they face a repetitive writing problem: writing captions in the right tone, coming up with hooks that stop the scroll, finding titles that rank, researching hashtags, and structuring scripts. Doing this manually for every post is slow and often produces generic results. General-purpose chatbots help, but the creator still has to write the right prompt each time and has nowhere to keep the good results.

CreatorSEO turns each of these tasks into a focused tool: the user provides a topic (and for captions, a platform and tone), and the app handles the prompt engineering and stores the output.

## Motivation

I started CreatorSEO to solve a problem I faced while creating videos and Shorts for my YouTube channel, Music Wall. Preparing content involved coming up with titles, hooks, hashtags, captions, and scripts, often using separate tools or repeating similar work. I wanted a single place where I could generate and organize these elements. What began as a solution to my own content-creation needs became an opportunity to build a complete application using Flask, Python, and AI.

## Features

- **Caption Generator** — 5 distinct captions for a topic, with platform and tone controls (`/caption`)
- **Hook Generator** — 10 scroll-stopping hooks using curiosity, emotion, urgency and storytelling (`/hook`)
- **Title Generator** — 10 clickable, SEO-oriented YouTube titles under 70 characters (`/title`)
- **Hashtag Generator** — 30 relevant hashtags mixing trending, niche and broad tags (`/hashtag`)
- **Script Generator** — a complete video script structured as Hook / Introduction / Main Content / Call To Action (`/script`)
- **CreateSEO Assistant** — a chat interface for content strategy, SEO and script-writing questions (`/chat`)
- **User accounts** — register, log in, log out with session-based authentication
- **History** — every generation is automatically saved per user and can be deleted
- **Favorites** — save any generated item with one click
- **Profile page** — account details plus counts of saved generations and favorites
- **Polished UI** — persistent sidebar, loading overlay during AI calls, copy-to-clipboard with toast notifications

## Technologies Used

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask 3.0 |
| AI | OpenRouter API (`openrouter/free` model via `POST /api/v1/chat/completions`) |
| Database | SQLite (`users.db`) via Python's built-in `sqlite3` |
| Frontend | Jinja2 templates, HTML, CSS, vanilla JavaScript |
| Configuration | `python-dotenv` for the API key |
| Deployment | Gunicorn + Render (`Procfile`) |

## Technical Architecture

The application follows a simple server-rendered MVC-style structure:

```mermaid
flowchart TD
    subgraph Flask["Flask application (app.py)"]
        Routes["Route handlers<br/>/, /register, /login, /dashboard,<br/>/caption, /hook, /title, /hashtag,<br/>/script, /chat, /history, /delete_history/{id},<br/>/favorites, /favorite, /profile, /logout"]
        Gen["AI generation functions<br/>generate_captions / generate_hooks /<br/>generate_titles / generate_hashtags /<br/>generate_scripts / chat_with_ai"]
        Templates["Jinja2 templates<br/>templates/*.html"]
        AIClient["ai.py<br/>ask_ai()"]
        Session["Flask session<br/>(login state)"]
    end

    subgraph Data["Database access"]
        DBModule["database.py<br/>connect() / create_tables()"]
        T1[("users")]
        T2[("history")]
        T3[("favorites")]
    end

    Browser["Browser (user)<br/>rendered HTML"]
    Assets["Static files<br/>static/script.js + style.css"]
    OR["OpenRouter API<br/>chat/completions endpoint"]

    Browser -- "form POST / page request" --> Routes
    Routes -- "render_template()" --> Templates
    Templates -- "rendered HTML" --> Browser
    Assets -. "served to browser" .-> Browser
    Routes -- "needs AI content" --> Gen
    Routes -- "session check" --> Session
    Gen -- "prompt" --> AIClient
    AIClient -- "HTTPS request" --> OR
    OR -- "generated text" --> AIClient
    AIClient --> Gen
    Routes -- "SQL via connect()" --> DBModule
    DBModule --> T1
    DBModule --> T2
    DBModule --> T3
```

**Component roles:**

- **Flask application (`app.py`)** — defines all routes, calls the AI generation functions, saves results to the database, and manages the user session. All rendering is server-side via Jinja2.
- **HTML templates (`templates/`)** — `base.html` provides the sidebar, loading overlay and footer; each feature page extends it. Form submissions are standard POST requests that return fully rendered pages.
- **CSS (`static/style.css`)** — all styling: layout, sidebar, cards, buttons, loading overlay, toasts, responsive behaviour.
- **JavaScript (`static/script.js`)** — progressive-enhancement only: shows a full-screen loading overlay while forms submit or pages navigate, disables submit buttons during requests, and provides copy-to-clipboard with toast feedback. The app works without it; it does not talk to any backend API.
- **SQLite database (`database.py`, `users.db`)** — three tables (`users`, `history`, `favorites`). Tables are created automatically at import time (`create_tables()` is called when `database.py` loads).
- **OpenRouter API (`ai.py`)** — a single `ask_ai(prompt)` function sends the prompt over HTTPS with the key from `.env` and returns the generated text.
- **AI generation functions (`app.py`)** — one function per tool (`generate_captions`, `generate_hooks`, `generate_titles`, `generate_hashtags`, `generate_scripts`, `chat_with_ai`). Each builds a task-specific prompt and post-processes the response (e.g. splitting list outputs into one item per line).
- **Authentication & sessions** — register inserts into `users`, login checks email+password and stores the username in the Flask session; every protected route checks `"user" in session` first and redirects to `/login` otherwise.

## How the AI Integration Works

1. The user submits a form (e.g. topic, platform, tone on `/caption`).
2. The route handler calls the matching generator in `app.py`, which builds a structured prompt with explicit rules (count, style, formatting).
3. The prompt is passed to `ask_ai()` in `ai.py`, which sends a `POST` request to `https://openrouter.ai/api/v1/chat/completions` using the `openrouter/free` model, `temperature` 0.7 and `max_tokens` 4000, with the API key loaded from `.env` via `python-dotenv`.
4. `ask_ai()` validates the response (raises clear errors on timeout, empty response or HTTP failure) and returns the generated text.
5. For list-based tools, the handler splits the response into lines and strips whitespace; for the script and chat tools, the text is returned as-is.
6. The result is saved to `history` (automatically) and rendered back into the same page template.

## Database Structure

Defined in `database.py` (SQLite file `users.db`):

```sql
users     (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL,
           email TEXT UNIQUE NOT NULL, password TEXT NOT NULL)
```

- `history.tool` stores which generator produced the content (`Caption`, `Hook`, `Title`, `Hashtag`, `Script`, `AI Chat`).
- Passwords are stored as Werkzeug password hashes (`pbkdf2:sha256:...`), never as plain text.
- History deletion (`/delete_history/<id>`) is scoped to the logged-in user (`WHERE id=? AND username=?`).
- The profile page counts rows per user with `SELECT COUNT(*)`.

## Installation

```bash
git clone https://github.com/aljo0123/CreatorSEO.git
cd CreatorSEO
pip install -r requirements.txt
```

## Environment Variable Setup

Create a `.env` file in the project root (never commit it — it is already in `.gitignore`) with **both** required variables:

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
SECRET_KEY=your_random_secret_key_here
```

- You can get a free OpenRouter key at [openrouter.ai/keys](https://openrouter.ai/keys).
- `SECRET_KEY` signs Flask session cookies. Generate one with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

If either variable is missing, the app refuses to start with a clear error message instead of failing later at request time.

## How to Run the Application

```bash
python app.py
```

Then open http://127.0.0.1:5000, register an account and log in.

For production-style serving (as deployed on Render):

```bash
gunicorn app:app
```

## Testing Information

Testing was done manually, feature by feature:

- **Authentication** — registered new accounts, verified duplicate emails are rejected ("User already exists"), logged in with correct and incorrect credentials, confirmed protected pages (`/dashboard`, `/chat`, `/history`, `/favorites`, `/profile`) redirect to `/login` when logged out, and that logout clears the session.
- **Password security (`security_check.py`)** — an automated check suite covering: new registration stores a Werkzeug hash (never plain text), correct-password login succeeds, incorrect-password login is rejected without altering the stored hash, pre-existing plain-text accounts still log in with their original password and are transparently upgraded to a hash on first successful login, session access to `/dashboard`, `/history`, `/favorites`, `/profile`, logout clearing the session, and duplicate-email rejection. **18/18 checks passed.** Run it with `python security_check.py`.
- **Each generator** — submitted topics on `/caption`, `/hook`, `/title`, `/hashtag` and `/script`, checked that results render, that caption count/format follows the prompt rules, and that every generation appears in `/history` for the logged-in user.
- **CreateSEO Assistant** — asked content-strategy questions on `/chat` and verified structured, complete answers and that replies are saved to history.
- **History & favorites** — favorited items from generator pages, verified they appear on `/favorites`, deleted history entries and confirmed only that user's rows were removed.
- **Cross-page UI behaviour** — verified the loading overlay appears during AI requests and pages, that it is dismissed on back/forward navigation (`pageshow` handler), and that copy-to-clipboard shows a toast.
- **Deployment** — verified the app runs under Gunicorn on Render.

I tested CreatorSEO feature by feature using the running Flask application and a real browser. I checked the landing page, registration, login, dashboard, all content-generation tools, CreateSEO Assistant, history, favorites, and profile. During testing, I discovered that some features worked individually but did not always behave correctly when connected to the rest of the application. I investigated these integration issues, corrected the problems, and repeated the browser tests to verify the results.

I also created security_check.py to automate verification of authentication, password hashing, legacy password migration, session handling, protected routes, and logout behavior. The suite contains 18 checks and was successfully run during the security-hardening process.

Testing helped me understand that an application must be evaluated through complete user interactions, not just by checking whether individual functions execute without errors.

## Known Limitations

- **No CSRF protection** on forms.
- **No rate limiting** on AI usage or login attempts.
- **Legacy plain-text passwords:** accounts registered before password hashing was added remain plain text in the database until their owner logs in once, at which point the login route transparently rewrites the password as a hash. A pre-migration backup of the database is kept in `backups/`.
- **Single-process SQLite.** Fine for a portfolio deployment, but not for concurrent production traffic; no migrations, and `database.py` also contains helper functions (`add_user`, `get_user`, etc.) that are currently unused because `app.py` does its own SQL.
- **No request-level error page.** If the AI call fails, the exception propagates as a Flask 500 rather than a friendly message in the UI.
- **Stateless AI chat.** Each CreateSEO Assistant message is sent on its own — the assistant has no memory of previous turns in a conversation.
- **Content is stored as plain text** (`str(content)`), so multi-item results are not structured in the database.

## Future Development Plans

- ~~Hash passwords with `werkzeug.security` and load the secret key from the environment~~ **Done (security hardening v1)**
- Add CSRF protection and friendly in-page error handling for AI failures
- Multi-turn memory for the CreateSEO Assistant
- Content calendar and analytics dashboard
- Export results to PDF
- Multi-language support and dark/light theme
- Social media scheduler and image generation

## Author

Joyson Dsouza

## License

This project is available for educational and portfolio purposes.
