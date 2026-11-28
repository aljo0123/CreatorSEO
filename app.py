from ai import ask_ai
from database import connect
from flask import Flask, render_template, request, redirect, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash

import os

from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("APP FILE :", os.path.abspath(__file__))
print("PROJECT  :", os.getcwd())
print("TEMPLATES:", os.path.abspath("templates"))
print("=" * 60)

app = Flask(__name__)
print("CREATORSEO APP.PY LOADED")

# Secret key is loaded from .env, never hard-coded or printed.
SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:

    raise RuntimeError(
        "SECRET_KEY not found. Add SECRET_KEY=... to your .env file."
    )

app.secret_key = SECRET_KEY


# ================= AI FUNCTIONS =================

def generate_captions(topic, platform, tone):

    prompt = f"""
You are an expert social media copywriter.

Generate 5 completely different captions.

Topic: {topic}
Platform: {platform}
Tone: {tone}

Requirements:
- Make every caption unique.
- Different writing style for each caption.
- Use emojis naturally.
- No numbering.
- One caption per line.
"""

    print("===== CALLING AI =====")

    response = ask_ai(prompt)

    print(response)

    captions = [
        line.strip()
        for line in response.split("\n")
        if line.strip()
    ]

    return captions

def generate_hooks(topic):

    prompt = f"""
You are a professional viral content strategist.

Generate 10 unique hooks for the topic: {topic}

Rules:
- Each hook must be different.
- Make them highly engaging.
- Use curiosity, emotion, urgency, storytelling and surprise.
- No numbering.
- One hook per line.
"""

    response = ask_ai(prompt)

    hooks = [
        line.strip()
        for line in response.split("\n")
        if line.strip()
    ]

    return hooks


def generate_titles(topic):

    prompt = f"""
You are an expert YouTube SEO strategist.

Generate 10 highly clickable titles.

Topic: {topic}

Rules:
- Make every title different.
- Mix curiosity, numbers, emotion and SEO.
- Keep titles under 70 characters.
- No numbering.
- One title per line.
"""

    response = ask_ai(prompt)

    titles = [
        line.strip()
        for line in response.split("\n")
        if line.strip()
    ]

    return titles


def generate_hashtags(topic):

    prompt = f"""
You are a social media growth expert.

Generate 30 highly relevant hashtags.

Topic: {topic}

Rules:
- Mix trending, niche and broad hashtags.
- Do not use numbering.
- One hashtag per line.
- Every hashtag must start with #.
- Do not repeat hashtags.
"""

    response = ask_ai(prompt)

    hashtags = [
        line.strip()
        for line in response.split("\n")
        if line.strip()
    ]

    return hashtags


def generate_scripts(topic):

    prompt = f"""
You are a professional YouTube and Instagram script writer.

Create a complete, engaging script.

Topic: {topic}

Format exactly like this:

Hook:
Introduction:
Main Content:
Call To Action:

Requirements:
- Make the hook attention-grabbing.
- Keep the introduction short.
- Provide useful and engaging main content.
- End with a strong call to action.
"""
    
#Chatbot
    response = ask_ai(prompt)

    return response

def chat_with_ai(message):

    prompt = f"""
You are CreateSEO Assistant, an expert AI assistant for content creators.

Help content creators with:
- YouTube
- Instagram
- TikTok
- Branding
- SEO
- Script writing
- Viral ideas
- Marketing

Response rules:
- Give complete, practical, well-structured answers.
- Use clear headings and bullet points when useful.
- Do not use emojis.
- Finish the entire response.

User:
{message}
"""

    return ask_ai(prompt)



# ================= HISTORY SAVE =================

def save_history(tool, content):

    if "user" in session and content:

        if isinstance(content, str) and not content.strip():
            return

        conn = connect()

        cursor = conn.execute(
            "INSERT INTO history(username,tool,content) VALUES(?,?,?)",
            (
                session["user"],
                tool,
                str(content)
            )
        )

        conn.commit()
        conn.close()
        return cursor.lastrowid

    return None

# ================= FAVORITES SAVE =================

def save_favorite(tool, content):

    if "user" not in session or not tool or not content:
        return "invalid"

    content = str(content)
    if not content.strip():
        return "invalid"

    conn = connect()
    existing = conn.execute(
        "SELECT id FROM favorites WHERE username=? AND tool=? AND content=? LIMIT 1",
        (session["user"], tool, content)
    ).fetchone()

    if existing:
        conn.close()
        return "exists"

    conn.execute(
        "INSERT INTO favorites(username,tool,content) VALUES(?,?,?)",
        (session["user"], tool, content)
    )

    conn.commit()
    conn.close()
    return "saved"

# ================= HOME =================

@app.route("/")
def home():

    return render_template("index.html")



# ================= REGISTER =================

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method=="POST":

        username=request.form["username"]
        email=request.form["email"]
        password=request.form["password"]


        conn=connect()

        try:

            conn.execute(
                "INSERT INTO users(username,email,password) VALUES(?,?,?)",
                (username,email,generate_password_hash(password))
            )

            conn.commit()
            conn.close()

            return redirect("/login")


        except:

            conn.close()

            return "User already exists"


    return render_template("register.html")



# ================= LOGIN =================

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method=="POST":

        email=request.form["email"]
        password=request.form["password"]


        conn=connect()

        row=conn.execute(
            "SELECT username, password FROM users WHERE email=?",
            (email,)
        ).fetchone()


        conn.close()


        if row:

            stored_password=row[1]

            # Werkzeug hashes start with "pbkdf2:" or "scrypt:".
            # Anything else is a legacy plain-text password.
            if stored_password.startswith(("pbkdf2:", "scrypt:")):

                valid=check_password_hash(stored_password,password)

            else:

                # Legacy plain-text account: verify directly, then
                # transparently upgrade it to a hashed password so the
                # account keeps working without a manual reset.
                valid=(stored_password==password)

                if valid:

                    conn=connect()

                    conn.execute(
                        "UPDATE users SET password=? WHERE email=?",
                        (
                            generate_password_hash(password),
                            email
                        )
                    )

                    conn.commit()
                    conn.close()

            if valid:

                session["user"]=row[0]

                return redirect("/dashboard")


        return "Invalid Login"


    return render_template("login.html")



# ================= DASHBOARD =================

@app.route("/dashboard")
def dashboard():

    if "user" not in session:

        return redirect("/login")


    return render_template(
        "dashboard.html",
        username=session["user"]
    )



# ================= CAPTION =================

@app.route("/caption", methods=["GET","POST"])
def caption():

    captions=None


    if request.method=="POST":

        topic=request.form["topic"]
        platform=request.form["platform"]
        tone=request.form["tone"]


        captions=generate_captions(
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



# ================= HOOK =================

@app.route("/hook", methods=["GET","POST"])
def hook():

    hooks=None


    if request.method=="POST":

        topic=request.form["topic"]

        hooks=generate_hooks(topic)

        save_history(
            "Hook",
            hooks
        )


    return render_template(
        "hook.html",
        hooks=hooks
    )



# ================= TITLE =================

@app.route("/title", methods=["GET","POST"])
def title():

    titles=None


    if request.method=="POST":

        topic=request.form["topic"]

        titles=generate_titles(topic)

        save_history(
            "Title",
            titles
        )


    return render_template(
        "title.html",
        titles=titles
    )



# ================= HASHTAG =================

@app.route("/hashtag", methods=["GET","POST"])
def hashtag():

    hashtags=None


    if request.method=="POST":

        topic=request.form["topic"]

        hashtags=generate_hashtags(topic)

        save_history(
            "Hashtag",
            hashtags
        )


    return render_template(
        "hashtag.html",
        hashtags=hashtags
    )



# ================= SCRIPT =================

@app.route("/script", methods=["GET","POST"])
def script():

    script=None


    if request.method=="POST":

        topic=request.form["topic"]

        script=generate_scripts(topic)

        save_history(
            "Script",
            script
        )


    return render_template(
        "script.html",
        script=script
    )



# ================= HISTORY =================

@app.route("/history")
def history():

    if "user" not in session:

        return redirect("/login")


    conn=connect()


    data = conn.execute(
    """
    SELECT id, tool, content
    FROM history
    WHERE username=?
    ORDER BY id DESC
    """,
    (session["user"],)
).fetchall()


    conn.close()


    return render_template(
    "history.html",
    history=data
)
    

# ================= DELETE HISTORY =================

@app.route("/delete_history/<int:id>")
def delete_history(id):

    if "user" not in session:
        return redirect("/login")

    conn = connect()

    conn.execute(
        "DELETE FROM history WHERE id=? AND username=?",
        (id, session["user"])
    )

    conn.commit()
    conn.close()

    return redirect("/history")

# ================= FAVORITES =================

@app.route("/favorites")
def favorites():

    if "user" not in session:

        return redirect("/login")

    conn = connect()

    data = conn.execute(
        "SELECT id, tool, content FROM favorites WHERE username=? ORDER BY id DESC",
        (session["user"],)
    ).fetchall()

    conn.close()

    return render_template(
        "favorites.html",
        favorites=data
    )

# ================= SAVE FAVORITE =================

@app.route("/favorite", methods=["POST"])
def favorite():

    if "user" not in session:
        return redirect("/login")

    history_id = request.form.get("history_id", type=int)
    if history_id is not None:
        conn = connect()
        history_row = conn.execute(
            "SELECT content FROM history WHERE id=? AND username=? AND tool='AI Chat'",
            (history_id, session["user"])
        ).fetchone()
        conn.close()

        if not history_row:
            return redirect(url_for("chat", favorite_status="unavailable"))

        status = save_favorite("AI Chat", history_row[0])
        return redirect(url_for(
            "chat",
            history_id=history_id,
            favorite_status=status
        ))

    tool = request.form.get("tool", "")
    content = request.form.get("content", "")
    save_favorite(tool, content)

    return redirect(request.referrer or url_for("favorites"))


@app.route("/delete_favorite/<int:id>")
def remove_favorite(id):

    if "user" not in session:
        return redirect("/login")

    conn = connect()
    conn.execute(
        "DELETE FROM favorites WHERE id=? AND username=?",
        (id, session["user"])
    )
    conn.commit()
    conn.close()

    return redirect(url_for("favorites"))

# ================= PROFILE =================

@app.route("/profile")
def profile():

    if "user" not in session:
        return redirect("/login")

    conn = connect()

    user = conn.execute(
        "SELECT username, email FROM users WHERE username=?",
        (session["user"],)
    ).fetchone()

    total_history = conn.execute(
        "SELECT COUNT(*) FROM history WHERE username=?",
        (session["user"],)
    ).fetchone()[0]

    total_favorites = conn.execute(
        "SELECT COUNT(*) FROM favorites WHERE username=?",
        (session["user"],)
    ).fetchone()[0]

    conn.close()

    return render_template(
        "profile.html",
        user=user,
        total_history=total_history,
        total_favorites=total_favorites
    )

# ================= AI CHAT =================

@app.route("/chat", methods=["GET", "POST"])
def chat():

    if "user" not in session:
        return redirect("/login")

    reply = None
    message = ""
    error = None
    history_id = request.args.get("history_id", type=int)
    favorite_status = request.args.get("favorite_status")
    if favorite_status not in ("saved", "exists", "invalid", "unavailable"):
        favorite_status = None

    if request.method == "POST":

        message = request.form.get("message", "").strip()

        if not message:
            error = "Please enter a message before sending."
        else:
            reply = chat_with_ai(message)

            history_id = save_history(
                "AI Chat",
                reply
            )
    elif history_id is not None:
        conn = connect()
        history_row = conn.execute(
            "SELECT content FROM history WHERE id=? AND username=? AND tool='AI Chat'",
            (history_id, session["user"])
        ).fetchone()
        conn.close()
        if history_row:
            reply = history_row[0]
        else:
            history_id = None

    return render_template(
        "chat.html",
        reply=reply,
        message=message,
        error=error,
        history_id=history_id,
        favorite_status=favorite_status
    )
# ================= LOGOUT =================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

print(app.url_map)

if __name__=="__main__":
    app.run(debug=True)
