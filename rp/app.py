from flask import Flask, render_template, request, redirect, session
from datetime import datetime

app = Flask(__name__)
app.secret_key = "quiz_secret_key"

# In-memory storage (Resets when server restarts)
users = {}
results_data = {}

questions = [
    {"question": "What is the LCM of 5, 10 and 15?", "options": ["10", "15", "30", "45"], "answer": "30"},
    {"question": "What comes next: 2, 4, 8, 16, ?", "options": ["18", "24", "32", "64"], "answer": "32"},
    {"question": "If A=1, B=2 then CAT=?", "options": ["24", "26", "27", "30"], "answer": "24"}
]

@app.route("/")
def home():
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if email in users:
            return render_template("register.html", error="Email already registered.")

        users[email] = {"name": name, "password": password}
        results_data[email] = []
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if email in users and users[email]["password"] == password:
            session["user"] = email
            return redirect("/dashboard")
        else:
            error = "Invalid Email or Password"
    return render_template("login.html", error=error)

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    email = session["user"]
    name = users[email]["name"]
    results = results_data.get(email, [])
    return render_template("dashboard.html", name=name, results=results)

@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if request.method == "POST":
        score = 0
        # i starts at 0, 1, 2...
        for i, q in enumerate(questions):
            # request.form.get("q0"), "q1", etc.
            user_answer = request.form.get(f"q{i}")
            
            if user_answer == q["answer"]:
                score += 1
        
        # Save results and redirect
        email = session["user"]
        results_data[email].append((score, datetime.now().strftime("%d-%m-%Y")))
        return render_template("result.html", score=score, total=len(questions))

    return render_template("quiz.html", questions=questions)
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)