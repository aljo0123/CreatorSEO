# CreatorSEO — MIT Maker Portfolio Project Page

**Project:** CreatorSEO — an AI content and SEO toolkit for creators
**Developer:** Joyson Dsouza
**Stack:** Python, Flask, SQLite, OpenRouter API, HTML/CSS/JavaScript
**Live deployment:** https://creatorseo-toolkit.onrender.com

---

## 1. Project Overview

CreatorSEO is a web application that turns the repetitive writing work of content creation into a set of focused, automated tools. A creator enters a topic, and CreatorSEO generates captions, hooks, video titles, hashtags, a full video script, or answers open strategy questions through a chat assistant. Every generation is saved to the user's history, and anything worth keeping can be starred into a favorites list.

What makes it more than a wrapper around a chatbot is the structure around the AI: six purpose-built prompt systems, per-user authentication and data isolation, automatic history capture, and a deliberately polished interface with loading states, copy-to-clipboard and toast feedback. The entire backend is roughly 650 lines of Python that I wrote and debugged myself.

## 2. The Problem I Wanted to Solve

Content creators publish on a schedule, and each post requires a small pile of written material before anything gets filmed or photographed: captions in the right tone, a hook that stops scrolling, a title that ranks in search, hashtags that actually match the content, and a script with a clear structure. Doing all of this by hand, every time, is slow and tends toward formulaic output.

General-purpose chatbots can do this work, but they push the engineering onto the user. The creator has to remember what a good prompt looks like for each task, retype the constraints every time, and then find somewhere to keep the results they liked. The friction is in the workflow, not in the model.

CreatorSEO removes that friction. Each writing task becomes a form with the right defaults baked in — topic, platform, tone for captions; just a topic for hooks and titles — and the results are stored automatically under the user's account.

## 3. Why I Decided to Build CreatorSEO

CreatorSEO started with a practical problem in my own workflow. While creating videos and Shorts for my YouTube channel, Music Wall, I regularly needed titles, hooks, hashtags, captions, and scripts. Managing these different parts of content creation separately made the process repetitive.

Instead of continuing to switch between tools, I decided to build something that brought these features together. My initial goal was simple: create a tool that I would actually use myself. As I developed it, the project grew into a full application with user accounts, content generation, history, favorites, and an AI assistant.

## 4. How I Designed the System

I made three design decisions early that shaped everything else.

**Server-rendered pages instead of a JavaScript SPA.** Each tool is a Flask route that accepts a POST form, calls the AI, saves the result and re-renders the same template with the output. This cut the project's complexity roughly in half: there is no client-side state to manage, no JSON API to design, no frontend framework, and every page works even if JavaScript is disabled. `static/script.js` adds only progressive enhancement — a full-screen loading overlay during requests, submit-button disabling, and clipboard copying with toasts.

**One generation function per tool, sharing one AI transport.** In `app.py`, `generate_captions`, `generate_hooks`, `generate_titles`, `generate_hashtags`, `generate_scripts` and `chat_with_ai` each own their prompt. They all funnel through a single `ask_ai(prompt)` function in `ai.py`, which is the only place that knows about HTTP headers, the API key, the model name and error handling. When I needed to change the model or fix a timeout, I changed one function.

**Content is tool-agnostic in the database.** The `history` and `favorites` tables store `(username, tool, content)` rather than having a table per tool. That decision let me add each new generator without touching the schema — adding the Script tool required no database changes at all.

The overall flow is simple and visible in the architecture diagram in the README: browser → Flask route → prompt builder → `ask_ai` → OpenRouter → response → post-processing → SQLite history → rendered template.

## 5. Technical Implementation

- **Flask application (`app.py`, ~650 lines)** — 14 routes covering landing, auth, five generators, chat, history (with delete), favorites, profile and logout. Every protected route begins with `if "user" not in session: return redirect("/login")`.
- **AI layer (`ai.py`)** — `ask_ai()` posts to OpenRouter's `chat/completions` endpoint using the `openrouter/free` model, `temperature` 0.7, `max_tokens` 4000, with a connect/read timeout of `(15, 240)` seconds. The API key is loaded from `.env` with `python-dotenv`; if it is missing, the app fails immediately at startup with a clear `RuntimeError` rather than producing broken requests later.
- **Database (`database.py`)** — SQLite through Python's built-in `sqlite3`. Three tables: `users`, `history`, `favorites`. Tables are created idempotently (`CREATE TABLE IF NOT EXISTS`) when the module loads, so a fresh clone works with no setup step.
- **Prompt engineering** — each generator's prompt specifies the role, the exact output count, style constraints and formatting ("one per line, no numbering"). The handlers post-process the response by splitting it into lines and stripping whitespace, so the templates always receive a clean list.
- **Frontend** — Jinja2 template inheritance (`base.html` provides the sidebar, loading overlay and footer; thirteen page templates extend it), one hand-written CSS file, and ~113 lines of vanilla JavaScript for UX behaviours.

## 6. AI Integration

The AI integration is deliberately thin and centralized. `ask_ai()` in `ai.py` is about 40 lines and handles the entire external dependency: it builds headers (including `HTTP-Referer` and `X-Title`, which OpenRouter uses for app attribution), sends the request with explicit timeouts, and converts failure modes — network errors, timeouts, empty responses — into readable `RuntimeError` messages.

The interesting engineering is in the prompts. Rather than one generic "help me with content" prompt, each tool has a prompt tuned to its output shape: the caption prompt forces five *stylistically different* captions with natural emoji use and no numbering, because numbered lists were breaking the line-splitting parser; the title prompt caps length at 70 characters for search display; the script prompt fixes a four-part structure (Hook / Introduction / Main Content / Call To Action) so results are comparable across topics; the assistant prompt suppresses emojis and demands complete, structured answers.

One trade-off I accepted: using a free-tier OpenRouter model keeps the project runnable for anyone with no cost, at the price of occasional variability in output quality and longer response times — which is exactly why I built the loading overlay.

## 7. Challenges and Debugging

**Duplicate history entries and unused code paths.** I initially wrote full CRUD helpers in `database.py` (`save_history`, `get_history`, `save_favorite`, …) and then wrote *second*, session-based versions directly in `app.py`. During testing I noticed `app.py`'s `save_history` was the one actually running, and that `database.py`'s helpers were dead code. I documented this honestly as a limitation rather than pretending the layering is clean — the fix (routing `app.py` through the `database.py` helpers) is on my future-work list.

**The loading overlay persisting after back-navigation.** When a user submitted a form, navigated back with the browser, and the page restored from cache, the overlay stayed on screen and made the app look frozen. I fixed it by listening for the `pageshow` event in `script.js` and calling `hideLoading()` unconditionally, which covers cache restores.

**Timeouts on the free model.** Free-tier models can be slow, and my first timeout setting was too aggressive — valid generations were being cut off. I moved to an explicit `(connect, read)` timeout tuple of `(15, 240)` seconds so a slow *response* isn't confused with a dead connection.

**List parsing breaking on numbered output.** Early caption results arrived as "1. …", "2. …" despite the prompt. I both strengthened the prompt ("No numbering") and kept the parser tolerant (it keeps any non-empty stripped line), so formatting drift produces cosmetic noise rather than crashes.

**Duplicate registration errors.** SQLite raises on the `UNIQUE` email constraint; I wrapped registration in `try/except` and return a plain "User already exists" message. (A proper flash-message version is on the improvement list.)

**One difficult debugging experience.** One of the most difficult problems I solved involved the interaction between AI-generated content and user history. Sometimes, generated results were not saved or displayed consistently across tools such as Caption, Hook, Title, and Script.

At first, I suspected the AI generation itself. However, tracing the application showed that the problem involved several connected components: Flask routes, database operations, and frontend requests. I followed the data from the user's input through the OpenRouter API, back into the application, and finally through the history and favorites systems.

I investigated each stage separately, checked the database operations, and tested the different generation features until I identified and fixed the underlying issue.

The challenge was that the problem was not isolated to one function. Changing one component without understanding the entire flow could introduce problems elsewhere. This experience taught me to look beyond the immediate error, understand how different components interact, and debug systematically instead of making random changes.

## 8. Testing and Verification

I tested manually, feature by feature, against the running app: registering and logging in (including wrong credentials and duplicate emails), confirming that all five protected pages redirect to `/login` when logged out, running every generator with real topics and checking both the rendered output and the corresponding `history` rows, favoriting items and verifying them on `/favorites`, deleting history entries and confirming only the logged-in user's rows are affected, and exercising the profile counts. I also verified the UI states: the overlay appearing during AI calls and being dismissed on cache-restored navigation, and clipboard toasts. Finally, the app runs under Gunicorn on Render, which confirmed it behaves identically outside the development server.

What surprised me most during testing was that a feature could work correctly on its own but behave differently when connected to the rest of the application.

For example, my AI generation tools worked individually, but browser testing revealed problems with how results appeared in the interface and how history and favorites updated after generation. Some issues only became visible through actual user interactions, rather than simply checking whether the code ran without errors.

I learned to test complete user journeys instead of assuming that individually working functions meant the entire application worked correctly. Browser automation and repeated testing also helped me identify problems that I might otherwise have overlooked.

## 9. What I Learned

- **Boundaries make systems manageable.** Centralizing all external-API knowledge in one `ask_ai()` function meant every later change to model, timeouts or error handling was a one-file change.
- **Prompts are code.** The wording, counts and formatting rules in each prompt are load-bearing: the "no numbering" rule exists because the parser depends on it. Treating prompts as part of the program, with constraints chosen for the downstream parser, was a genuine shift in how I think about AI integration.
- **Server-rendered is a legitimate architecture.** I did not need a SPA to deliver a responsive-feeling product; a loading overlay plus template inheritance covered the UX.
- **Databases are a design commitment.** Choosing a generic `(username, tool, content)` schema made every new tool nearly free to add — the inverse of the dead-code situation in `database.py`, which taught me to delete or consolidate abstraction layers I don't actually use.
- **Security basics matter and are visible in review.** Plain-text passwords and a hard-coded secret key are the first things any reviewer will find, so I documented them as known limitations and made hardening the top item on the roadmap. (Both were fixed in the security-hardening pass: Werkzeug hashes with transparent legacy migration, and an environment-loaded `SECRET_KEY`, verified by an automated 18-check suite in `security_check.py`.)

Building CreatorSEO taught me that creating a useful product involves much more than writing code. I developed patience, problem-solving skills, and a stronger understanding of the importance of thinking from the user's perspective.

Sometimes, a feature worked technically but was not intuitive or convenient to use. Those situations made me reconsider my approach and improve the experience rather than settling for something that merely functioned.

I also learned to take ownership of a project, make independent decisions, and continue improving even when I did not immediately know the solution. Most importantly, I realised that building something is only the beginning. Testing assumptions, understanding problems, and refining the experience are what turn an idea into a useful product.

## 10. Future Improvements

Priority-ordered, all genuine gaps in the current code:

1. ~~Hash passwords (`werkzeug.security`) and move the Flask secret key into the environment.~~ **Done (security hardening v1)**
2. Add CSRF protection to all forms.
3. Route all database access through `database.py` and remove the duplicated SQL in `app.py`.
4. Friendly in-page error handling when the AI call fails, instead of a raw 500.
5. Multi-turn memory for the CreateSEO Assistant.
6. Rate limiting / usage quotas per user.
7. Content calendar, analytics, PDF export, multi-language support and a social scheduler as the product grows.
