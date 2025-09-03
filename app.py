# app.py
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import os

# ----------------- APP & DB SETUP -----------------
app = Flask(__name__)
app.secret_key = "your_secret_key_here"

# Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///Sam.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
db = SQLAlchemy(app)  # single instance, initialized here

# Login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"

# ----------------- MODELS -----------------
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(200), nullable=False)
    profile_pic = db.Column(db.String(200), nullable=True)
    quote = db.Column(db.String(300), nullable=False)
    rank = db.Column(db.String(50), default="Bronze")
    level = db.Column(db.Integer, default=1)
    points = db.Column(db.Integer, default=0)
    strength = db.Column(db.Integer, default=50)
    health = db.Column(db.Integer, default=50)
    growth = db.Column(db.Integer, default=50)
    wisdom = db.Column(db.Integer, default=50)
    finance = db.Column(db.Integer, default=50)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    alarm_time = db.Column(db.DateTime, nullable=True)


class StudyLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    started_at = db.Column(db.String(50))
    ended_at = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<StudyLog {self.subject} - {self.duration} min>"


# app.py or models.py
class Quest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    difficulty = db.Column(db.String(50), nullable=False)
    xp = db.Column(db.Integer, default=10)  # <--- MUST ADD
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ----------------- ROUTES -----------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        quote = request.form["quote"]

        if User.query.filter_by(username=username).first():
            flash("Username already exists. Please choose another one.", "danger")
            return render_template("register.html")

        file = request.files.get("profile_pic")
        filename = None
        if file and file.filename != "":
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            filename = file.filename
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        new_user = User(username=username, password=password, profile_pic=filename, quote=quote)
        db.session.add(new_user)
        db.session.commit()
        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for("profile"))
        else:
            flash("Invalid username or password", "danger")
            return render_template("login.html")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Logged out successfully", "success")
    return redirect(url_for("login"))


@app.route("/profile")
@login_required
def profile():
    return render_template("dashboard/profile.html", user=current_user)


# ----------------- TASKS -----------------
@app.route("/tasks")
@login_required
def tasks_page():
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    return render_template("dashboard/tasks.html", tasks=tasks, user=current_user)


@app.route("/add_task", methods=["POST"])
def add_task():
    title = request.form.get("title")
    time_str = request.form.get("time")
    alarm_time = datetime.strptime(time_str, "%Y-%m-%dT%H:%M") if time_str else None
    if title:
        new_task = Task(title=title, alarm_time=alarm_time)
        db.session.add(new_task)
        db.session.commit()
    return redirect(url_for("tasks_page"))


@app.route("/complete_task/<int:task_id>", methods=["POST"])
@login_required
def complete_task(task_id):
    task = Task.query.get_or_404(task_id)
    if not task.completed:
        task.completed = True
        current_user.points += 10
        current_user.strength += 2
        db.session.commit()
    return jsonify(success=True, points=current_user.points)


@app.route("/delete_task/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for("tasks_page"))


# ----------------- ACADEMICS -----------------
@app.route("/academics")
@login_required
def academics():
    return render_template("dashboard/academics.html", user=current_user)


@app.route("/add_study_log", methods=["POST"])
@login_required
def add_study_log():
    subject = request.form.get("subject", "Study")
    duration = int(request.form.get("duration", 0))
    notes = request.form.get("notes", "")
    started_at = request.form.get("started_at")
    ended_at = request.form.get("ended_at")

    log = StudyLog(user_id=current_user.id, subject=subject, duration=duration,
                   notes=notes, started_at=started_at, ended_at=ended_at)
    db.session.add(log)

    earned_points = max(1, duration // 5)
    current_user.points += earned_points
    current_user.wisdom += earned_points // 2

    db.session.commit()
    return jsonify(success=True, points=current_user.points, earned=earned_points)


@app.route("/get_study_logs")
@login_required
def get_study_logs():
    logs = StudyLog.query.filter_by(user_id=current_user.id).order_by(StudyLog.created_at.desc()).all()
    data = [{"subject": l.subject, "duration": l.duration, "notes": l.notes,
             "created_at": l.created_at.strftime("%Y-%m-%d %H:%M")} for l in logs]
    return jsonify(data)


@app.route("/delete_study_log/<int:log_id>", methods=["DELETE"])
def delete_study_log(log_id):
    log = StudyLog.query.get_or_404(log_id)
    db.session.delete(log)
    db.session.commit()
    return jsonify({'message': 'Study log deleted successfully!'})


# ----------------- QUESTS -----------------
# import here to avoid circular import
from backend.quest_utils import generate_quests, check_and_regenerate_quests

@app.route("/quests")
@login_required
def quests():
    # Pass `db` and `Quest` explicitly
    check_and_regenerate_quests(current_user.id, db, Quest)
    user_quests = Quest.query.filter_by(user_id=current_user.id).all()
    return render_template(
    "dashboard/quests.html",
    quests=user_quests,
    user=current_user  # pass the logged-in user
)

@app.route("/complete_quest/<int:quest_id>", methods=["POST"])
@login_required
def complete_quest(quest_id):
    quest = Quest.query.get_or_404(quest_id)
    if quest.user_id != current_user.id:
        return jsonify(success=False, message="Unauthorized"), 403

    if not quest.completed:
        quest.completed = True
        gained_xp = quest.resource or 10 
        current_user.points += gained_xp
        db.session.commit()

    return jsonify(success=True, points=current_user.points, gained_xp=gained_xp)

@app.route("/voice_command", methods=["POST"])
@login_required
def voice_command():
    data = request.get_json()
    cmd = data.get("command", "").lower()
    response = {"success": False, "message": "Command not recognized."}

    # ---- TASK COMMANDS ----
    if "add task" in cmd:
        task_name = cmd.replace("add task", "").strip()
        if task_name:
            new_task = Task(title=task_name)
            db.session.add(new_task)
            db.session.commit()
            response = {"success": True, "message": f"Task '{task_name}' added!"}

    elif "complete task" in cmd:
        try:
            task_id = int(cmd.split("complete task")[1].strip())
            task = Task.query.get(task_id)
            if task:
                task.completed = True
                current_user.points += 10
                db.session.commit()
                response = {"success": True, "message": f"Task {task_id} marked complete!"}
        except:
            response = {"success": False, "message": "Could not find task ID."}

    # ---- QUEST COMMANDS ----
    elif "complete quest" in cmd:
        try:
            quest_id = int(cmd.split("complete quest")[1].strip())
            quest = Quest.query.get(quest_id)
            if quest and quest.user_id == current_user.id:
                quest.completed = True
                current_user.points += 10
                db.session.commit()
                response = {"success": True, "message": f"Quest {quest_id} completed!"}
        except:
            response = {"success": False, "message": "Could not find quest ID."}

    # ---- STUDY LOG COMMANDS ----
    elif "log study" in cmd:
        # Example: "log study physics 60 minutes"
        try:
            parts = cmd.split()
            subject = parts[2]
            duration = int(parts[3])
            log = StudyLog(user_id=current_user.id, subject=subject, duration=duration, started_at="", ended_at="")
            db.session.add(log)
            current_user.points += max(1, duration // 5)
            db.session.commit()
            response = {"success": True, "message": f"Logged {duration} min of {subject} study."}
        except:
            response = {"success": False, "message": "Failed to log study."}

    return jsonify(response)


# ----------------- RUN APP -----------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
