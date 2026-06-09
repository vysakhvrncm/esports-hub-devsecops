from flask import Flask, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv
import os
from flask_talisman import Talisman
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import bleach

load_dotenv()

app = Flask(__name__)
Talisman(
    app,
    force_https=False,
    content_security_policy={
        "default-src": "'self'",
        "style-src": ["'self'", "'unsafe-inline'"]
    }
)

limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=["100 per hour"]
)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="player")

class Tournament(db.Model):
    __tablename__ = "tournaments"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    game = db.Column(db.String(50), nullable=False)
    prize_pool = db.Column(db.Float, default=0)

class Team(db.Model):
    __tablename__ = "teams"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    game = db.Column(db.String(50), nullable=False)
    manager = db.Column(db.String(100), nullable=False)

class Article(db.Model):
    __tablename__ = "articles"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    game_tag = db.Column(db.String(50), nullable=False)

def layout(content):
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Esports Hub</title>
        <style>
            body {{
                margin:0;
                font-family:Arial, sans-serif;
                background:linear-gradient(135deg,#020617,#1e1b4b);
                color:white;
            }}
            nav {{
                background:rgba(0,0,0,.5);
                padding:18px 40px;
                display:flex;
                justify-content:space-between;
                align-items:center;
            }}
            nav a {{
                color:#e0e7ff;
                text-decoration:none;
                margin-left:18px;
                font-weight:bold;
            }}
            .hero {{
                padding:60px 40px;
                text-align:center;
            }}
            .hero h1 {{
                font-size:48px;
                color:#38bdf8;
            }}
            .hero p {{
                color:#cbd5e1;
                font-size:18px;
            }}
            .cards {{
                display:grid;
                grid-template-columns:repeat(auto-fit,minmax(230px,1fr));
                gap:25px;
                padding:30px 60px;
            }}
            .card {{
                background:rgba(255,255,255,.09);
                padding:25px;
                border-radius:16px;
                border:1px solid rgba(255,255,255,.15);
                box-shadow:0 10px 25px rgba(0,0,0,.3);
            }}
            .card h3 {{
                color:#22d3ee;
            }}
            .form-box {{
                max-width:460px;
                margin:40px auto;
                background:rgba(255,255,255,.1);
                padding:35px;
                border-radius:18px;
                box-shadow:0 10px 25px rgba(0,0,0,.3);
            }}
            input, select {{
                width:100%;
                padding:12px;
                margin:10px 0;
                border-radius:8px;
                border:none;
            }}
            button {{
                width:100%;
                padding:12px;
                background:#38bdf8;
                color:#020617;
                border:none;
                border-radius:8px;
                font-weight:bold;
                cursor:pointer;
            }}
            .error {{
                color:#fecaca;
            }}
            footer {{
                text-align:center;
                padding:25px;
                color:#94a3b8;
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
                <a href="/dashboard">Dashboard</a>
                <a href="/tournaments">Tournaments</a>
                <a href="/teams">Teams</a>
                <a href="/news">News</a>
            </div>
        </nav>
        {content}
        <footer>AWS DevSecOps Capstone | Flask + RDS + ALB + S3</footer>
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
        <div class="card"><h3>🏆 Tournaments</h3><p>Create and manage esports tournaments using Amazon RDS.</p></div>
        <div class="card"><h3>👥 Teams</h3><p>Register esports teams and team managers.</p></div>
        <div class="card"><h3>🛡️ Secure Login</h3><p>Passwords protected with bcrypt hashing.</p></div>
        <div class="card"><h3>☁️ Cloud Hosted</h3><p>Hosted using EC2, ALB, RDS, S3 and CloudWatch.</p></div>
    </section>
    """)

@app.route("/health")
def health():
    return "OK", 200

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            hashed_pw = bcrypt.generate_password_hash(request.form["password"]).decode("utf-8")
            user = User(
                username=request.form["username"],
                email=request.form["email"],
                password=hashed_pw,
                role=request.form.get("role", "player")
            )
            db.session.add(user)
            db.session.commit()
            return redirect("/login")
        except Exception as e:
            db.session.rollback()
            return layout(f"<div class='form-box'><h2 class='error'>Registration Error</h2><p>{str(e)}</p></div>")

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
@limiter.limit("5 per minute")
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()
        if user and bcrypt.check_password_hash(user.password, request.form["password"]):
            session["user"] = user.username
            session["role"] = user.role
            return redirect("/dashboard")
        return layout("<div class='form-box'><h2 class='error'>Invalid Login</h2><a href='/login'>Try Again</a></div>")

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
        <div class="card"><h3>Users</h3><p>User accounts are stored in Amazon RDS MySQL.</p></div>
        <div class="card"><h3>Security</h3><p>Passwords are hashed using bcrypt.</p></div>
        <div class="card"><h3>Access Control</h3><p>Player, Manager and Admin roles are supported.</p></div>
    </section>
    """)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/tournaments", methods=["GET", "POST"])
def tournaments():
    if request.method == "POST":
        if session.get("role") != "admin":
            return layout("<div class='form-box'><h2 class='error'>Access Denied</h2><p>Only admin users can create tournaments.</p></div>")

        try:
            t = Tournament(
                name=bleach.clean(request.form["name"]),
                game=bleach.clean(request.form["game"]),
                prize_pool=float(request.form["prize_pool"])
            )
            db.session.add(t)
            db.session.commit()
            return redirect("/tournaments")
        except Exception as e:
            db.session.rollback()
            return layout(f"<div class='form-box'><h2 class='error'>Tournament Error</h2><p>{str(e)}</p></div>")

    cards = ""
    for t in Tournament.query.all():
        admin_actions = ""
        if session.get("role") == "admin":
            admin_actions = f"""
            <p>
                <a href="/edit_tournament/{t.id}">Edit</a> |
                <a href="/delete_tournament/{t.id}" onclick="return confirm('Delete this tournament?')">Delete</a>
            </p>
            """

        cards += f"""
        <div class="card">
            <h3>{t.name}</h3>
            <p>Game: {t.game}</p>
            <p>Prize Pool: ₹{t.prize_pool}</p>
            {admin_actions}
        </div>
        """

    if cards == "":
        cards = "<div class='card'><h3>No tournaments yet</h3><p>No tournaments available.</p></div>"

    create_form = ""
    if session.get("role") == "admin":
        create_form = """
        <div class="form-box">
            <h2>Create Tournament</h2>
            <form method="POST">
                <input name="name" placeholder="Tournament Name" required>
                <input name="game" placeholder="Game Name" required>
                <input name="prize_pool" placeholder="Prize Pool" required>
                <button type="submit">Create Tournament</button>
            </form>
        </div>
        """
    else:
        create_form = "<div class='card'><h3>User Access</h3><p>Normal users can view tournaments but cannot create, edit, or delete them.</p></div>"

    return layout(f"""
    <section class="hero">
        <h1>Tournament Manager</h1>
        <p>Create, edit, delete and view tournaments stored in Amazon RDS MySQL.</p>
    </section>
    {create_form}
    <section class="cards">{cards}</section>
    """)

@app.route("/edit_tournament/<int:id>", methods=["GET", "POST"])
def edit_tournament(id):
    if session.get("role") != "admin":
        return layout("<div class='form-box'><h2 class='error'>Access Denied</h2><p>Only admin users can edit tournaments.</p></div>")

    t = Tournament.query.get_or_404(id)

    if request.method == "POST":
        t.name = bleach.clean(request.form["name"])
        t.game = bleach.clean(request.form["game"])
        t.prize_pool = float(request.form["prize_pool"])
        db.session.commit()
        return redirect("/tournaments")

    return layout(f"""
    <section class="hero">
        <h1>Edit Tournament</h1>
        <p>Update tournament details.</p>
    </section>
    <div class="form-box">
        <form method="POST">
            <input name="name" value="{t.name}" required>
            <input name="game" value="{t.game}" required>
            <input name="prize_pool" value="{t.prize_pool}" required>
            <button type="submit">Update Tournament</button>
        </form>
    </div>
    """)


@app.route("/delete_tournament/<int:id>")
def delete_tournament(id):
    if session.get("role") != "admin":
        return layout("<div class='form-box'><h2 class='error'>Access Denied</h2><p>Only admin users can delete tournaments.</p></div>")

    t = Tournament.query.get_or_404(id)
    db.session.delete(t)
    db.session.commit()
    return redirect("/tournaments")

@app.route("/teams", methods=["GET", "POST"])
def teams():
    if request.method == "POST":
        try:
            team = Team(
                name=bleach.clean(request.form["name"]),
                game=bleach.clean(request.form["game"]),
                manager=bleach.clean(request.form["manager"])
            )
            db.session.add(team)
            db.session.commit()
            return redirect("/teams")
        except Exception as e:
            db.session.rollback()
            return layout(f"<div class='form-box'><h2 class='error'>Team Error</h2><p>{str(e)}</p></div>")

    cards = ""
    for team in Team.query.all():
        cards += f"""
        <div class="card">
            <h3>{team.name}</h3>
            <p>Game: {team.game}</p>
            <p>Manager: {team.manager}</p>
        </div>
        """

    if cards == "":
        cards = "<div class='card'><h3>No teams yet</h3><p>Create your first esports team below.</p></div>"

    return layout(f"""
    <section class="hero">
        <h1>Team Management</h1>
        <p>Create esports teams and store them securely in Amazon RDS.</p>
    </section>
    <div class="form-box">
        <h2>Create Team</h2>
        <form method="POST">
            <input name="name" placeholder="Team Name" required>
            <input name="game" placeholder="Game Name" required>
            <input name="manager" placeholder="Manager Name" required>
            <button type="submit">Create Team</button>
        </form>
    </div>
    <section class="cards">{cards}</section>
    """)

@app.route("/news", methods=["GET", "POST"])
def news():
    if request.method == "POST":
        try:
            article = Article(
                title=bleach.clean(request.form["title"]),
                content=bleach.clean(request.form["content"]),
                game_tag=bleach.clean(request.form["game_tag"])
            )
            db.session.add(article)
            db.session.commit()
            return redirect("/news")
        except Exception as e:
            db.session.rollback()
            return layout(f"<div class='form-box'><h2 class='error'>News Error</h2><p>{str(e)}</p></div>")

    cards = ""
    for article in Article.query.all():
        cards += f"""
        <div class="card">
            <h3>{article.title}</h3>
            <p><b>Game:</b> {article.game_tag}</p>
            <p>{article.content}</p>
        </div>
        """

    if cards == "":
        cards = "<div class='card'><h3>No news yet</h3><p>Create your first esports article below.</p></div>"

    return layout(f"""
    <section class="hero">
        <h1>News Feed</h1>
        <p>Create and publish esports news articles stored in Amazon RDS.</p>
    </section>

    <div class="form-box">
        <h2>Create News Article</h2>
        <form method="POST">
            <input name="title" placeholder="Article Title" required>
            <input name="game_tag" placeholder="Game Tag e.g. BGMI / Valorant" required>
            <input name="content" placeholder="Article Content" required>
            <button type="submit">Publish Article</button>
        </form>
    </div>

    <section class="cards">{cards}</section>
    """)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5000)
