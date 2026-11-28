# CreatorSEO — Technical Overview

A code-level walkthrough of the current implementation. All references point to real code in this repository.

---

## 1. Project Structure

```text
CreatorSEO/
├── app.py               # Flask app: 14 routes, 6 AI generator functions, session checks
├── ai.py                # Single AI transport: ask_ai() → OpenRouter chat/completions
├── database.py          # sqlite3 schema + helpers; create_tables() runs at import
├── requirements.txt     # Flask, python-dotenv, requests, gunicorn
├── Procfile             # Render deployment: gunicorn entrypoint
├── .env                 # OPENROUTER_API_KEY, SECRET_KEY (gitignored)
├── static/
│   ├── style.css        # All styling
│   ├── script.js        # Loading overlay, submit disabling, copy-to-clipboard, toasts
│   └── logo.png
├── templates/
│   ├── base.html        # Sidebar, loading overlay, footer; Jinja2 blocks
│   ├── index.html       # Landing page (public)
│   ├── login.html / register.html
│   ├── dashboard.html
│   ├── caption.html / hook.html / title.html / hashtag.html / script.html
│   ├── chat.html        # CreateSEO Assistant
│   ├── history.html / favorites.html / profile.html
│   └── templates.html   # Templates/branding page
├── screenshots/         # Real UI screenshots (see docs/SCREENSHOT_CHECKLIST.md)
└── docs/                # Portfolio documentation
```

**Run:** `python app.py` (development) or `gunicorn app:app` (production, per `Procfile`).

## 2. Request–Response Flow (standard pages)

1. Browser issues `GET`/`POST` to a route in `app.py` (e.g. `@app.route("/caption", methods=["GET","POST"])`, app.py:334).
2. Protected routes start with a session guard: `if "user" not in session: return redirect("/login")` (e.g. `dashboard()`, app.py:318–322).
3. For `POST`, form fields are read from `request.form` (app.py:340–344).
4. The route calls its generator function, then `save_history(tool, content)` (app.py:194–210) persists `(session["user"], tool, str(content))` into `history`.
5. The route returns `render_template(...)` with the results; Jinja2 renders inside `base.html`'s `content` block.
6. `static/script.js` shows a branded full-screen overlay on form submit or navigation (script.js:58–79, 82–113) and hides it again on `pageshow` (script.js:53–55), which covers back/forward cache restores. Submit buttons are disabled during requests to prevent double submissions.

There is no client-side rendering or JSON API — every page is fully rendered server-side.

## 3. AI Request–Response Flow

All external AI calls pass through one function: `ask_ai(prompt)` in `ai.py:17`.

1. **Key loading** — `OPENROUTER_API_KEY` is read from `.env` via `python-dotenv` at module import (ai.py:7). If absent, the process exits immediately with `RuntimeError("OPENROUTER_API_KEY not found...")` (ai.py:9–12) — a fail-fast guard rather than a broken request later.
2. **Request** — `requests.post` to `https://openrouter.ai/api/v1/chat/completions` (ai.py:14, 39–44) with headers `Authorization: Bearer <key>`, `HTTP-Referer`, `X-Title` (ai.py:19–24); body specifies model `openrouter/free`, `temperature: 0.7`, `max_tokens: 4000` (ai.py:26–36).
3. **Timeouts** — explicit `(connect, read)` tuple `(15, 240)` seconds (ai.py:43): slow *generation* is tolerated; a dead connection fails in 15s.
4. **Validation** — `raise_for_status()`, then a check that `choices` exists and is non-empty (ai.py:46–51). Failure modes are converted to readable `RuntimeError`s: `Timeout` → "AI request timed out. Please try again." (ai.py:55–58); other `RequestException` → "AI request failed: …" (ai.py:60–63).
5. **Prompt construction** — each generator in `app.py` owns its prompt with explicit constraints: counts (5 captions, 10 hooks/titles, 30 hashtags), style rules, and formatting ("No numbering. One per line." — app.py:22–37, 55–66, 79–94, 107–122, 135–156, 163–188). The chat prompt defines the CreateSEO Assistant persona and topic domains (app.py:163–188).
6. **Post-processing** — list-based tools split the response into stripped non-empty lines (e.g. `generate_captions`, app.py:45–51). Script and chat results are returned verbatim.

## 4. Database Operations

`database.py` uses Python's built-in `sqlite3` against file `users.db` (database.py:3). `create_tables()` runs at module import (database.py:126), so the schema exists on first run with zero setup.

Tables (database.py:15–44):

```sql
users     (id, username, email UNIQUE, password)
history   (id, username, tool, content, created_at DEFAULT CURRENT_TIMESTAMP)
favorites (id, username, tool, content, created_at DEFAULT CURRENT_TIMESTAMP)
```

Operations actually exercised by the routes:

| Operation | Where | SQL shape |
|---|---|---|
| Register | app.py:~270 | `INSERT INTO users(...) VALUES(?,?,?)` with `generate_password_hash(password)`; wrapped in `try/except` → "User already exists" on UNIQUE violation |
| Login lookup | app.py:~305 | `SELECT username, password FROM users WHERE email=?` followed by hash verification (see §6) |
| Save generation | app.py:198–210 | `INSERT INTO history(username,tool,content)` |
| List history | app.py:489–497 | `SELECT id, tool, content FROM history WHERE username=? ORDER BY id DESC` |
| Delete history | app.py:519–522 | `DELETE FROM history WHERE id=? AND username=?` (user-scoped) |
| Save favorite | app.py:563–568 | `INSERT INTO favorites(username, tool, content)` |
| List favorites | app.py:540–543 | `SELECT id, tool, content FROM favorites WHERE username=? ORDER BY id DESC` |
| Profile counts | app.py:585–598 | `SELECT COUNT(*) FROM history/favorites WHERE username=?` |

All statements are parameterized — no string-formatted SQL anywhere. Connections are opened and closed per operation.

## 5. Error Handling

- **AI layer (best coverage):** fail-fast on missing key; distinct `RuntimeError`s for timeout, generic request failure and empty response (ai.py:38–63). `response.raise_for_status()` catches HTTP errors.
- **Registration:** `try/except` around the insert catches the UNIQUE email constraint and returns "User already exists" (app.py:255–272). Bare `except` is used — broader than necessary.
- **Auth guards:** every protected route redirects to `/login` rather than erroring when unauthenticated.
- **Delete safety:** history deletion filters on both `id` and `username`, so one user cannot delete another's rows by URL manipulation (app.py:519–522).
- **Known gaps:** an AI `RuntimeError` currently propagates as a Flask 500 (no friendly error page); login failure returns a plain-text "Invalid Login" (app.py:308); there is no global error handler or 404 template.

## 6. Security Considerations

**Implemented (verified by `security_check.py`, 18/18 checks passing):**
- **Password hashing with Werkzeug.** Registration stores `generate_password_hash(password)` (app.py, register route); login fetches the stored hash by email and verifies it with `check_password_hash` (app.py, login route). Passwords are never stored as plain text for new accounts.
- **Legacy password migration.** Accounts registered before hardening stored plain-text passwords. On login, if the stored value is a Werkzeug hash (`pbkdf2:`/`scrypt:` prefix) it is checked with `check_password_hash`; if it is plain text, it is verified directly and — only on a successful login — transparently rewritten as a hash in the same request. Existing accounts keep working with their original passwords, no manual reset required. A pre-migration database backup is kept in `backups/`. One legacy account (`liveqa1@example.com`) remains plain text until its owner logs in once (the `test` account has already been upgraded).
- **Environment-loaded secret key.** `app.secret_key` is read from `SECRET_KEY` in `.env` via `python-dotenv` (app.py, module top). A missing key raises `RuntimeError` at startup (fail-fast, same pattern as the OpenRouter key in `ai.py`); the value is never printed or logged.
- Parameterized SQL throughout (SQL injection resistance).
- Server-side session auth via Flask's signed-cookie sessions; session cleared on logout.
- Per-user data scoping on every history/favorites query.
- API key kept out of source control in `.env` (gitignored) and read at runtime.
- Same-origin form posts to Flask routes.

**Known weaknesses (documented, intentional roadmap items):**
1. **No CSRF tokens** on forms.
2. **No rate limiting** on AI usage or login attempts — a logged-in user can issue unlimited generations, and login has no throttle.
3. **No input validation/length limits** on form fields.

## 7. Current Technical Limitations

- **Duplicated data-access layer:** `database.py` contains helper functions (`add_user`, `get_user`, `save_history`, `get_favorites`, `delete_favorite` — database.py:52–123) that are unused because `app.py` performs its own SQL with its own session-based `save_history`/`save_favorite` (app.py:194–230). Consolidating these is the main cleanup item.
- **Stateless chat:** each CreateSEO Assistant message is sent as a fresh single-message conversation (ai.py:28–33) — no multi-turn memory.
- **Content stored as plain text:** `str(content)` in `history.content`; multi-item results are not structured for later querying.
- **Single-file SQLite:** fine for portfolio-scale traffic; would need a migration to PostgreSQL/MySQL for concurrency.
- **Server-rendered only:** no JSON API, so a future mobile client or SPA would require new endpoints.
- **Debug mode in dev run:** `app.run(debug=True)` (app.py:646) — production uses Gunicorn via the Procfile, so this is development-only.
