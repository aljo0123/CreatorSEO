# CreatorSEO — Screenshot Checklist

All screenshots below were captured from the **real running application with real AI output** on a 1920×1080 viewport (full-page captures, dark theme). A dedicated demo account (`makerdemo`) was used so no personal credentials appear.

Save location: `screenshots/`.

## Required — all captured ✅

| # | Filename | Page | Status | Notes |
|---|---|---|---|---|
| 1 | `landing.png` | `/` | ✅ Captured | Public landing page, logged-out session. |
| 2 | `dashboard.png` | `/dashboard` | ✅ Captured | Hub with all tools, personalized greeting. |
| 3 | `caption.png` | `/caption` | ✅ Captured | Real generated set of 5 captions below the form (topic "morning productivity routine", Instagram / Motivational). |
| 4 | `script.png` | `/script` | ✅ Captured | Real script with the four-part Hook / Introduction / Main Content / Call To Action structure. |
| 5 | `assistant.png` | `/chat` | ✅ Captured | Real strategy question ("How should a new YouTube channel pick its first five video topics?") and structured answer. |
| 6 | `history.png` | `/history` | ✅ Captured | Multiple real entries (AI Chat, Script, Caption) with delete buttons in frame. |
| 7 | `favorites.png` | `/favorites` | ✅ Captured | 3 real favorites of different tool types (Caption, Script, AI Chat), saved via the app's own favorite action. |
| 8 | `profile.png` | `/profile` | ✅ Captured | Demo account details plus generation/favorite counts. |

## Optional extras

| Filename | Page | Status | Notes |
|---|---|---|---|
| `hook.png` | `/hook` | ✅ Captured | Recaptured with current CreatorSEO branding (old file showed the previous design). |
| `title.png` | `/title` | ✅ Captured | Real 10-title list. |
| `hashtag.png` | `/hashtag` | ✅ Captured | Real hashtag list. |
| `loading-overlay.png` | during a generation | ✅ Captured | The branded loading overlay as it appears during an AI request. |
| `architecture.png` | README Mermaid diagram | ⬜ Pending export | The diagram lives in `README.md`. Export instructions are below. |

### How to export `architecture.png` (manual, ~2 minutes)

1. Open <https://mermaid.live> in your browser.
2. Open `README.md`, copy the entire contents of the ` ```mermaid ` code block in the **Technical Architecture** section (everything between ` ```mermaid ` and the closing ` ``` `).
3. Paste it into the diagram editor on mermaid.live — the flowchart renders in the preview pane.
4. In the **Actions** panel, choose **PNG** and set the background to the theme that matches the screenshots (dark, e.g. `#0b1120`, to blend with the app's dark theme).
5. Download and save the file as `screenshots/architecture.png`.

Do not edit the diagram text while pasting — the node labels and arrows in `README.md` are verified against the actual code and must stay exactly as written.

This export is the last remaining item on the checklist; everything else above is captured.

## Superseded files

- `chat.png` — old screenshot from the previous "CreatorAI Toolkit" branding. Superseded by `assistant.png` (the checklist now uses that filename). It can be deleted before publishing, or kept; nothing references it.

## Quality checks (verified at capture time)

- [x] Every AI-output screenshot contains **real generated content** (no mocked text).
- [x] No personal email/password visible — a demo account (`makerdemo` / `makerdemo@example.com`) was used.
- [x] No browser chrome, tabs, bookmarks or dev tools in frame (headless, viewport-only captures).
- [x] All screenshots use the same 1920×1080 viewport.
- [x] File names match this checklist so the README/portfolio references resolve.
