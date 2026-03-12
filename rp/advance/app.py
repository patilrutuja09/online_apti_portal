from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "aptitude_portal_2024"

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE, password TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS questions (id INTEGER PRIMARY KEY AUTOINCREMENT, question TEXT, option1 TEXT, option2 TEXT, option3 TEXT, option4 TEXT, correct TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS results (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, score INTEGER, date TEXT)")
    
    # Pre-load sample data if empty
    cursor.execute("SELECT COUNT(*) FROM questions")
    if cursor.fetchone()[0] == 0:
        samples = [
            ("What is the average of first five prime numbers?", "5.2", "5.6", "5.4", "6.0", "5.6"),
            ("A clock strikes once at 1 o'clock, twice at 2 o'clock... how many times in 24 hours?", "78", "156", "144", "160", "156"),
            ("If 5 workers build a wall in 10 days, how many days for 10 workers?", "5", "10", "20", "2", "5")
        ]
        cursor.executemany("INSERT INTO questions (question, option1, option2, option3, option4, correct) VALUES (?,?,?,?,?,?)", samples)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    return redirect(url_for('login'))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            conn = get_db()
            conn.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                         (request.form["name"], request.form["email"], request.form["password"]))
            conn.commit()
            return redirect(url_for('login'))
        except:
            return render_template("register.html", error="Email already exists!")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email=? AND password=?", 
                            (request.form["email"], request.form["password"])).fetchone()
        if user:
            session["user_id"], session["name"] = user["id"], user["name"]
            return redirect(url_for('dashboard'))
        return render_template("login.html", error="Invalid Credentials")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session: return redirect(url_for('login'))
    conn = get_db()
    results = conn.execute("SELECT score, date FROM results WHERE user_id=? ORDER BY id DESC", (session["user_id"],)).fetchall()
    return render_template("dashboard.html", name=session["name"], results=results)

@app.route("/quiz")
def quiz():
    if "user_id" not in session: return redirect(url_for('login'))
    conn = get_db()
    questions = conn.execute("SELECT * FROM questions ORDER BY RANDOM() LIMIT 10").fetchall()
    return render_template("quiz.html", questions=questions)

@app.route("/submit", methods=["POST"])
def submit():
    score = 0
    conn = get_db()
    questions = conn.execute("SELECT id, correct FROM questions").fetchall()
    for q in questions:
        if request.form.get(str(q["id"])) == q["correct"]:
            score += 1
    
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn.execute("INSERT INTO results (user_id, score, date) VALUES (?, ?, ?)", (session["user_id"], score, date_str))
    conn.commit()
    
    status = "Pass" if score >= 5 else "Fail"
    return render_template("result.html", score=score, percentage=(score*10), status=status, name=session["name"], date=date_str)

@app.route("/leaderboard")
def leaderboard():
    conn = get_db()
    players = conn.execute("""SELECT users.name, MAX(results.score) as top, results.date FROM results 
                              JOIN users ON results.user_id = users.id GROUP BY users.id 
                              ORDER BY top DESC LIMIT 10""").fetchall()
    return render_template("leaderboard.html", players=players)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    conn = get_db()
    if request.method == "POST":
        conn.execute("INSERT INTO questions (question, option1, option2, option3, option4, correct) VALUES (?,?,?,?,?,?)",
                     (request.form["question"], request.form["op1"], request.form["op2"], request.form["op3"], request.form["op4"], request.form["correct"]))
        conn.commit()
    questions = conn.execute("SELECT * FROM questions ORDER BY id DESC").fetchall()
    return render_template("admin.html", questions=questions)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)