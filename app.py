from ai import ask_ai
from flask import Flask, render_template, request, redirect, session, url_for
from database import connect
import os

print("=" * 60)
print("APP FILE :", os.path.abspath(__file__))
print("PROJECT  :", os.getcwd())
print("TEMPLATES:", os.path.abspath("templates"))
print("=" * 60)

app = Flask(__name__)
app.secret_key = "creatorai123"

print("USING NEW APP.PY")
print("CHAT ROUTE LOADED")


# ============================================================
# AI GENERATORS
# ============================================================

def generate_captions(topic, platform, tone):
    prompt = f"""
You are an expert social media copywriter.

Generate 5 completely different captions.

Topic: {topic}
Platform: {platform}
Tone: {tone}

Requirements:
- Every caption must be unique.
- Use different writing styles.
- Use emojis naturally.
- No numbering.
- One caption per line.
- Complete the entire response.
"""

    response = ask_ai(prompt)

    return [
        line.strip()
        for line in response.split("\n")
        if line.strip()
    ]


def generate_hooks(topic):
    prompt = f"""
You are a professional viral content strategist.

Generate 10 unique hooks for:

Topic: {topic}

Rules:
- Every hook must be different.
- Use curiosity, emotion, urgency, storytelling and surprise.
- No numbering.
- One hook per line.
- Complete the entire response.
"""

    response = ask_ai(prompt)

    return [
        line.strip()
        for line in response.split("\n")
        if line.strip()
    ]


def generate_titles(topic):
    prompt = f"""
You are an expert YouTube SEO strategist.

Generate 10 highly clickable YouTube titles.

Topic: {topic}

Rules:
- Every title must be different.
- Mix curiosity, numbers, emotion and SEO.
- Keep titles under 70 characters.
- No numbering.
- One title per line.
- Complete the entire response.
"""

    response = ask_ai(prompt)

    return [
        line.strip()
        for line in response.split("\n")
        if line.strip()
    ]


def generate_hashtags(topic):
    prompt = f"""
You are a social media growth expert.

Generate 30 highly relevant hashtags.

Topic: {topic}

Rules:
- Mix broad, niche and relevant hashtags.
- Every hashtag must start with #.
- Do not repeat hashtags.
- No numbering.
- One hashtag per line.
- Complete the entire response.
"""

    response = ask_ai(prompt)

    return [
        line.strip()
        for line in response.split("\n")
        if line.strip()
    ]


def generate_scripts(topic):
    prompt = f"""
You are a professional YouTube and Instagram script writer.

Create a complete engaging script.

Topic: {topic}

Use this exact structure:

Hook:
Introduction:
Main Content:
Call To Action:

Requirements:
- Make the hook attention-grabbing.
- Keep the introduction concise.
- Make the main content useful.
- End with a strong CTA.
- Complete every section.
"""

    return ask_ai(prompt)


# ============================================================
# CREATORAI ASSISTANT
# ============================================================

def chat_with_ai(message):

    prompt = f"""
You are CreatorAI Assistant, an expert AI assistant for content creators.

Your job is to provide complete, useful and practical answers.

You specialize in:

- YouTube
- Instagram
- TikTok
- Video editing
- Content strategy
- Branding
- SEO
- Script writing
- Hooks
- Titles
- Captions
- Hashtags
- Audience growth
- Marketing
- Creator workflows
- Channel strategy
- Content calendars
- Social media growth

IMPORTANT RESPONSE RULES:

1. Answer the user's complete request.
2. Do NOT stop halfway through a list.
3. Do NOT stop halfway through a section.
4. If the user asks for a strategy, provide the complete strategy.
5. Use clear headings.
6. Use numbered sections when appropriate.
7. Use bullet points and tables when useful.
8. Give practical recommendations.
9. If the user provides a detailed request, address all major points.
10. Finish the response completely.
11. Do not say "I can continue" or "let me know if you want the rest."
12. Do not unnecessarily shorten the response.
13. Keep the answer relevant to the user's request.
14. Do not add unrelated information.

If the user asks for a YouTube strategy, include relevant areas such as:

- Goal
- Target audience
- Channel positioning
- Content pillars
- Video ideas
- Upload strategy
- Shorts strategy
- SEO
- Titles
- Thumbnails
- Descriptions
- Playlists
- Audience growth
- Analytics
- Monetization
- Branding
- Long-term growth plan

However, only include these sections when they are relevant to the user's request.

USER REQUEST:
{message}

Now provide the COMPLETE answer.
"""

    return ask_ai(prompt)


# ============================================================
# HISTORY
# ============================================================

def save_history(tool, content):

    if "user" not in session:
        return

    conn = connect()

    conn.execute(
        """
        INSERT INTO history(username, tool, content)
        VALUES (?, ?, ?)
        """,
        (
            session["user"],
            tool,
            str(content)
        )
    )

    conn.commit()
    conn.close()


# ============================================================
# FAVORITES
# ============================================================

def save_favorite(tool, content):

    if "user" not in session:
        return

    conn = connect()

    conn.execute(
        """
        INSERT INTO favorites(username, tool, content)
        VALUES (?, ?, ?)
        """,
        (
            session["user"],
            tool,
            str(content)
        )
    )

    conn.commit()
    conn.close()


# ============================================================
# HOME
# ============================================================

@app.route("/")
def home():
    return redirect(url_for("login"))


# ============================================================
# REGISTER
# ============================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        conn = connect()

        try:

            conn.execute(
                """
                INSERT INTO users(username, email, password)
                VALUES (?, ?, ?)
                """,
                (
                    username,
                    email,
                    password
                )
            )

            conn.commit()
            conn.close()

            return redirect("/login")

        except Exception:

            conn.close()

            return "User already exists"

    return render_template("register.html")


# ============================================================
# LOGIN
# ============================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = connect()

        user = conn.execute(
            """
            SELECT username
            FROM users
            WHERE email=? AND password=?
            """,
            (
                email,
                password
            )
        ).fetchone()

        conn.close()

        if user:

            session["user"] = user[0]

            return redirect("/dashboard")

        return "Invalid Login"

    return render_template("login.html")


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",
        username=session["user"]
    )


# ============================================================
# CAPTION AI
# ============================================================

@app.route("/caption", methods=["GET", "POST"])
def caption():

    captions = None

    if request.method == "POST":

        topic = request.form["topic"]
        platform = request.form["platform"]
        tone = request.form["tone"]

        captions = generate_captions(
            topic,
            platform,
            tone
        )

        save_history(
            "Caption",
            captions
        )

    return render_template(
        "caption.html",
        captions=captions
    )


# ============================================================
# HOOK AI
# ============================================================

@app.route("/hook", methods=["GET", "POST"])
def hook():

    hooks = None

    if request.method == "POST":

        topic = request.form["topic"]

        hooks = generate_hooks(topic)

        save_history(
            "Hook",
            hooks
        )

    return render_template(
        "hook.html",
        hooks=hooks
    )


# ============================================================
# TITLE AI
# ============================================================

@app.route("/title", methods=["GET", "POST"])
def title():

    titles = None

    if request.method == "POST":

        topic = request.form["topic"]

        titles = generate_titles(topic)

        save_history(
            "Title",
            titles
        )

    return render_template(
        "title.html",
        titles=titles
    )


# ============================================================
# HASHTAG AI
# ============================================================

@app.route("/hashtag", methods=["GET", "POST"])
def hashtag():

    hashtags = None

    if request.method == "POST":

        topic = request.form["topic"]

        hashtags = generate_hashtags(topic)

        save_history(
            "Hashtag",
            hashtags
        )

    return render_template(
        "hashtag.html",
        hashtags=hashtags
    )


# ============================================================
# SCRIPT AI
# ============================================================

@app.route("/script", methods=["GET", "POST"])
def script():

    script_content = None

    if request.method == "POST":

        topic = request.form["topic"]

        script_content = generate_scripts(topic)

        save_history(
            "Script",
            script_content
        )

    return render_template(
        "script.html",
        script=script_content
    )


# ============================================================
# HISTORY
# ============================================================

@app.route("/history")
def history():

    if "user" not in session:
        return redirect("/login")

    conn = connect()

    data = conn.execute(
        """
        SELECT id, tool, content
        FROM history
        WHERE username=?
        ORDER BY id DESC
        """,
        (
            session["user"],
        )
    ).fetchall()

    conn.close()

    return render_template(
        "history.html",
        history=data
    )


# ============================================================
# DELETE HISTORY
# ============================================================

@app.route("/delete_history/<int:id>")
def delete_history(id):

    if "user" not in session:
        return redirect("/login")

    conn = connect()

    conn.execute(
        """
        DELETE FROM history
        WHERE id=? AND username=?
        """,
        (
            id,
            session["user"]
        )
    )

    conn.commit()
    conn.close()

    return redirect("/history")


# ============================================================
# FAVORITES
# ============================================================

@app.route("/favorites")
def favorites():

    if "user" not in session:
        return redirect("/login")

    conn = connect()

    data = conn.execute(
        """
        SELECT id, tool, content
        FROM favorites
        WHERE username=?
        ORDER BY id DESC
        """,
        (
            session["user"],
        )
    ).fetchall()

    conn.close()

    return render_template(
        "favorites.html",
        favorites=data
    )


# ============================================================
# SAVE FAVORITE
# ============================================================

@app.route("/favorite", methods=["POST"])
def favorite():

    if "user" not in session:
        return redirect("/login")

    tool = request.form["tool"]
    content = request.form["content"]

    conn = connect()

    conn.execute(
        """
        INSERT INTO favorites(username, tool, content)
        VALUES (?, ?, ?)
        """,
        (
            session["user"],
            tool,
            content
        )
    )

    conn.commit()
    conn.close()

    return redirect(
        request.referrer or "/favorites"
    )


# ============================================================
# PROFILE
# ============================================================

@app.route("/profile")
def profile():

    if "user" not in session:
        return redirect("/login")

    conn = connect()

    user = conn.execute(
        """
        SELECT username, email
        FROM users
        WHERE username=?
        """,
        (
            session["user"],
        )
    ).fetchone()

    total_history = conn.execute(
        """
        SELECT COUNT(*)
        FROM history
        WHERE username=?
        """,
        (
            session["user"],
        )
    ).fetchone()[0]

    total_favorites = conn.execute(
        """
        SELECT COUNT(*)
        FROM favorites
        WHERE username=?
        """,
        (
            session["user"],
        )
    ).fetchone()[0]

    conn.close()

    return render_template(
        "profile.html",
        user=user,
        total_history=total_history,
        total_favorites=total_favorites
    )


# ============================================================
# CREATORAI ASSISTANT
# ============================================================

@app.route("/chat", methods=["GET", "POST"])
def chat():

    if "user" not in session:
        return redirect("/login")

    reply = None

    if request.method == "POST":

        message = request.form.get(
            "message",
            ""
        ).strip()

        if message:

            reply = chat_with_ai(message)

            save_history(
                "AI Chat",
                reply
            )

    return render_template(
        "chat.html",
        reply=reply
    )


# ============================================================
# LOGOUT
# ============================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# ============================================================
# START APP
# ============================================================

print(app.url_map)

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(
            os.environ.get(
                "PORT",
                5000
            )
        ),
        debug=True
    )