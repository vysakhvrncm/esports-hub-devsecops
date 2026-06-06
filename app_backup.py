from flask import Flask, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="player")

class Tournament(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    game = db.Column(db.String(50), nullable=False)
    prize_pool = db.Column(db.Float, default=0)

def layout(content):
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Esports Hub</title>
        <style>
            body {{
                margin: 0;
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #0f172a, #1e1b4b);
                color: white;
            }}
            nav {{
                background: rgba(0,0,0,0.45);
                padding: 18px 40px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            nav a {{
                color: #e0e7ff;
                text-decoration: none;
                margin-left: 20px;
                font-weight: bold;
            }}
            .hero {{
                padding: 80px 60px;
                text-align: center;
            }}
            .hero h1 {{
                font-size: 56px;
                margin-bottom: 10px;
                color: #38bdf8;
            }}
            .hero p {{
                font-size: 20px;
                color: #cbd5e1;
            }}
            .cards {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                gap: 25px;
                padding: 40px 60px;
            }}
            .card {{
                background: rgba(255,255,255,0.09);
                border: 1px solid rgba(255,255,255,0.15);
                padding: 25px;
                border-radius: 16px;
                box-shadow: 0 10px 25px rgba(0,0,0,0.3);
            }}
            .card h3 {{
                color: #22d3ee;
            }}
            .form-box {{
                max-width: 420px;
                margin: 70px auto;
                background: rgba(255,255,255,0.1);
                padding: 35px;
                border-radius: 18px;
            }}
            input, select {{
                width: 100%;
                padding: 12px;
                margin: 10px 0;
                border-radius: 8px;
                border: none;
            }}
            button {{
                width: 100%;
                padding: 12px;
                margin-top: 15px;
                border: none;
                border-radius: 8px;
                background: #38bdf8;
                color: #020617;
                font-weight: bold;
                cursor: pointer;
            }}
            footer {{
                text-align: center;
                padding: 25px;
                color: #94a3b8;
            }}
        </style>
    </head>
    <body>
        <nav>
            <h2>🎮 Esports Hub</h2>
            <div>
                <a href="/">Home</a>
                <a href="/register">Register</a>
                <a href="/login">Login</a>
                <a href="/tournaments">Tournaments</a>
                <a href="/dashboard">Dashboard</a>
            </div>
        </nav>
        {content}
        <footer>Cloud-Based Secure Web Application | AWS DevSecOps Capstone</footer>
    </body>
    </html>
    """

@app.route("/")
def home():
    return layout("""
    <section class="hero">
        <h1>Welcome to Esports Hub</h1>
        <p>Manage tournaments, teams, players, rankings and esports news on AWS.</p>
    </section>
    <section class="cards">
        <div class="card"><h3>🏆 Tournaments</h3><p>Create and manage esports tournaments.</p></div>
        <div class="card"><h3>👥 Teams</h3><p>Register teams and manage players.</p></div>
        <div class="card"><h3>📊 Leaderboard</h3><p>Track rankings and performance.</p></div>
        <div class="card"><h3>🛡️ Secure Cloud</h3><p>Built with Flask, RDS, ALB, S3 and CloudWatch.</p></div>
    </section>
    """)

@app.route("/health")
def health():
    return "OK", 200

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        hashed_pw = bcrypt.generate_password_hash(request.form["password"]).decode("utf-8")
        user = User(username=request.form["username"], email=request.form["email"], password=hashed_pw, role=request.form.get("role", "player"))
        db.session.add(user)
        db.session.commit()
        return redirect("/login")
    return layout("""
    <div class="form-box">
        <h2>Create Account</h2>
        <form method="POST">
            <input name="username" placeholder="Username" required>
            <input name="email" placeholder="Email" required>
            <input type="password" name="password" placeholder="Password" required>
            <select name="role">
                <option value="player">Player</option>
                <option value="manager">Team Manager</option>
                <option value="admin">Admin</option>
            </select>
            <button type="submit">Register</button>
        </form>
    </div>
    """)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()
        if user and bcrypt.check_password_hash(user.password, request.form["password"]):
            session["user"] = user.username
            session["role"] = user.role
            return redirect("/dashboard")
        return layout("<div class='form-box'><h2>Invalid Login</h2><a href='/login'>Try again</a></div>")
    return layout("""
    <div class="form-box">
        <h2>Login</h2>
        <form method="POST">
            <input name="email" placeholder="Email" required>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Login</button>
        </form>
    </div>
    """)

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return layout(f"""
    <section class="hero">
        <h1>Dashboard</h1>
        <p>Welcome, {session['user']} | Role: {session['role']}</p>
    </section>
    <section class="cards">
        <div class="card"><h3>User Management</h3><p>Admin/user role-based access demo.</p></div>
        <div class="card"><h3>Database</h3><p>User data saved securely in Amazon RDS MySQL.</p></div>
        <div class="card"><h3>Security</h3><p>Passwords protected using bcrypt hashing.</p></div>
    </section>
    """)

@app.route("/tournaments", methods=["GET", "POST"])
def tournaments():
    if request.method == "POST":
        tournament = Tournament(
            name=request.form["name"],
            game=request.form["game"],
            prize_pool=float(request.form["prize_pool"])
        )
        db.session.add(tournament)
        db.session.commit()
        return redirect("/tournaments")

    data = Tournament.query.all()
    tournament_cards = ""
    for t in data:
        tournament_cards += f"""
        <div class="card">
            <h3>{t.name}</h3>
            <p>Game: {t.game}</p>
            <p>Prize Pool: ₹{t.prize_pool}</p>
        </div>
        """

    return layout(f"""
    <section class="hero">
        <h1>Tournament Manager</h1>
        <p>Create and manage esports tournaments stored in Amazon RDS MySQL.</p>
    </section>

    <div class="form-box">
        <h2>Create Tournament</h2>
        <form method="POST">
            <input name="name" placeholder="Tournament Name" required>
            <input name="game" placeholder="Game Name" required>
            <input name="prize_pool" placeholder="Prize Pool" required>
            <button type="submit">Create Tournament</button>
        </form>
    </div>

    <section class="cards">
        {tournament_cards}
    </section>
    """)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5000)
