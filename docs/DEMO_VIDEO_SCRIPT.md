# CreatorSEO — Demo Video Script (90–120 seconds)

Target length: **~100 seconds**. Record at 1920×1080, browser fullscreen, logged into a real account with some existing history and favorites so those pages aren't empty. Use your own real generations — do not fabricate results.

| # | Segment | Timestamp |
|---|---|---|
| 1 | Opening introduction | 0:00 – 0:10 |
| 2 | Dashboard overview | 0:10 – 0:25 |
| 3 | AI generation feature (Caption Generator) | 0:25 – 0:50 |
| 4 | CreateSEO Assistant | 0:50 – 1:10 |
| 5 | History and favorites | 1:10 – 1:25 |
| 6 | Brief technical explanation | 1:25 – 1:40 |
| 7 | Closing statement | 1:40 – 1:50 |

---

## 1. Opening introduction (0:00 – 0:10)

**On screen:** Landing page (`/`), then click Login.

**Narration:**
> "This is CreatorSEO — an AI content and SEO toolkit for creators that I built with Python, Flask and the OpenRouter API. Let me show you how it works."

## 2. Dashboard overview (0:10 – 0:25)

**On screen:** Log in, land on `/dashboard`. Slowly sweep across the sidebar so all tools are visible: Caption AI, Hook AI, Title AI, Hashtag AI, Script AI, CreateSEO Assistant, plus History, Favorites and Profile.

**Narration:**
> "After logging in, the dashboard gives me six tools. Each one takes a topic and generates ready-to-use content — captions, hooks, titles, hashtags, full scripts — plus a chat assistant for strategy questions."

## 3. AI generation feature — Caption Generator (0:25 – 0:50)

**On screen:** `/caption`. Enter a real topic (e.g. "beginner home workouts"), pick a platform and tone, submit. The loading overlay appears, then the five captions render. Hover one and copy it with the toast.

**Narration:**
> "Here's the Caption Generator. I enter a topic, choose the platform and the tone, and the app sends a carefully structured prompt to the AI — it asks for five stylistically different captions with natural emoji use and no numbering. The result is saved to my history automatically. I can copy any caption in one click."

*(If you'd rather feature another tool, substitute the same flow on `/script` — the four-part script structure shows well on screen.)*

## 4. CreateSEO Assistant (0:50 – 1:10)

**On screen:** `/chat`. Ask a real strategy question, e.g. "How should a new YouTube channel pick its first five video topics?" Let the structured answer render.

**Narration:**
> "For open-ended questions, there's the CreateSEO Assistant. It's the same AI layer, but with a prompt tuned for structured, practical strategy answers — and like every tool, the reply is saved to my history."

## 5. History and favorites (1:10 – 1:25)

**On screen:** `/history` — scroll to show different tool types and timestamps; delete one entry. Then `/favorites`.

**Narration:**
> "Everything I generate is stored per user in the history page, and I can delete anything. Anything worth keeping I star as a favorite. The profile page shows my totals."

## 6. Brief technical explanation (1:25 – 1:40)

**On screen:** Either the README architecture diagram on GitHub, or a quick flash of the project files (`app.py`, `ai.py`, `database.py`, `templates/`).

**Narration:**
> "Under the hood: Flask routes handle each tool, a single function sends every prompt to OpenRouter's API, and results live in a SQLite database with three tables — users, history and favorites. The whole backend is under seven hundred lines of Python."

## 7. Closing statement (1:40 – 1:50)

**On screen:** Back on the dashboard, or the live deployed URL.

**Narration:**
> "CreatorSEO is deployed on Render and it's fully open to explore. Thanks for watching."

---

### Recording tips

- The narration is a **guide, not a word-for-word script**. Speak naturally in your own words; keep each segment's key points and stay within the timestamps.
- Do the caption generation live (real AI call) — the loading overlay is part of the UX you built; don't cut it.
- Have 2–3 topics pre-typed in a text file so you don't fumble spelling on camera.
- One take per segment, cut together — no need for a single continuous take.
