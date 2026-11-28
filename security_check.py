"""Security hardening verification for CreatorSEO.

Runs against the real users.db (backup exists in backups/).
Creates a temp test user, verifies all flows, then removes it.
"""

from app import app
from database import connect
from werkzeug.security import check_password_hash

results = []


def check(name, ok):
    results.append((name, ok))
    print(("PASS" if ok else "FAIL"), "-", name)


client = app.test_client()

# ---- 1. New user registration ----
r = client.post("/register", data={
    "username": "secqa_user",
    "email": "secqa_user@example.com",
    "password": "SecQA-Test-123",
}, follow_redirects=False)
check("registration returns redirect to /login", r.status_code == 302 and "/login" in r.headers["Location"])

# ---- 2. Password hash storage ----
conn = connect()
row = conn.execute(
    "SELECT password FROM users WHERE email=?", ("secqa_user@example.com",)
).fetchone()
conn.close()
stored = row[0] if row else ""
check("stored password is a werkzeug hash (not plaintext)",
      stored.startswith(("pbkdf2:", "scrypt:")))
check("stored hash validates against the original password",
      check_password_hash(stored, "SecQA-Test-123"))

# duplicate registration still rejected
r2 = client.post("/register", data={
    "username": "secqa_user2",
    "email": "secqa_user@example.com",
    "password": "x",
})
check("duplicate email registration rejected", r2.status_code == 200 and "already exists" in r2.get_data(as_text=True))

# ---- 3. Login: correct password ----
r = client.post("/login", data={
    "email": "secqa_user@example.com",
    "password": "SecQA-Test-123",
}, follow_redirects=False)
check("login with correct password redirects to /dashboard",
      r.status_code == 302 and "/dashboard" in r.headers["Location"])

# ---- 4. Session functionality ----
r = client.get("/dashboard")
check("dashboard accessible with session (session works)",
      r.status_code == 200 and b"secqa_user" in r.get_data())

# ---- 5. History and favorites access ----
r = client.get("/history")
check("history page accessible with session", r.status_code == 200)
r = client.get("/favorites")
check("favorites page accessible with session", r.status_code == 200)
r = client.get("/profile")
check("profile page accessible with session", r.status_code == 200)

# ---- 6. Logout ----
r = client.get("/logout", follow_redirects=False)
check("logout redirects to home", r.status_code == 302)
r = client.get("/dashboard", follow_redirects=False)
check("protected page redirects to /login after logout",
      r.status_code == 302 and "/login" in r.headers["Location"])

# ---- 7. Login: incorrect password ----
c2 = app.test_client()
r = c2.post("/login", data={
    "email": "secqa_user@example.com",
    "password": "wrong-password",
}, follow_redirects=False)
body = r.get_data(as_text=True)
check("login with incorrect password rejected", "Invalid Login" in body)
conn = connect()
same = conn.execute(
    "SELECT password FROM users WHERE email=?", ("secqa_user@example.com",)
).fetchone()[0]
conn.close()
check("failed login did not alter stored hash", same == stored)

# ---- 8. Existing (legacy) account compatibility ----
# 'test' / legacy plain-text account existed before this change.
c3 = app.test_client()
legacy_pw = None
conn = connect()
legacy = conn.execute(
    "SELECT password FROM users WHERE email='enlightenedpast@gmail.com'"
).fetchone()
conn.close()
if legacy:
    legacy_pw = legacy[0]

if legacy_pw and not legacy_pw.startswith(("pbkdf2:", "scrypt:")):
    # still plain-text: log in with the real password, expect hash upgrade
    r = c3.post("/login", data={
        "email": "enlightenedpast@gmail.com",
        "password": legacy_pw,
    }, follow_redirects=False)
    check("legacy account login with original password succeeds",
          r.status_code == 302 and "/dashboard" in r.headers["Location"])
    conn = connect()
    upgraded = conn.execute(
        "SELECT password FROM users WHERE email='enlightenedpast@gmail.com'"
    ).fetchone()[0]
    conn.close()
    check("legacy password transparently upgraded to hash",
          upgraded.startswith(("pbkdf2:", "scrypt:")))
    check("upgraded hash still validates against original password",
          check_password_hash(upgraded, legacy_pw))
    # wrong password still rejected
    c4 = app.test_client()
    r = c4.post("/login", data={
        "email": "enlightenedpast@gmail.com",
        "password": "definitely-wrong",
    })
    check("legacy account rejects wrong password after upgrade",
          "Invalid Login" in r.get_data(as_text=True))
else:
    print("SKIP - legacy account already hashed (upgraded in an earlier run)")
    if legacy_pw:
        # verify wrong password is rejected via hash path
        c4 = app.test_client()
        r = c4.post("/login", data={
            "email": "enlightenedpast@gmail.com",
            "password": "definitely-wrong",
        })
        check("legacy account rejects wrong password (hash path)",
              "Invalid Login" in r.get_data(as_text=True))

# ---- cleanup test user ----
conn = connect()
conn.execute("DELETE FROM users WHERE email='secqa_user@example.com'")
conn.commit()
conn.close()
print("\ntest user secqa_user removed from database")

passed = sum(1 for _, ok in results if ok)
print(f"\nRESULT: {passed}/{len(results)} checks passed")
if passed != len(results):
    raise SystemExit(1)
