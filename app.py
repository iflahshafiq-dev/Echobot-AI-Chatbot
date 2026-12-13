from flask import Flask, render_template, request, redirect, jsonify, flash
from flask_login import LoginManager, login_required, current_user
from flask_mail import Mail, Message
from werkzeug.utils import secure_filename
from pypdf import PdfReader

from models import db, User, Business
from auth import auth
from chat import get_ai_reply
import stripe
import os
import secrets

# ================== CONFIG ==================

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# ---------- FILE UPLOAD ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB
ALLOWED_EXTENSIONS = {"pdf", "txt"}

# ---------- MAIL ----------
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_DEFAULT_SENDER") or os.getenv("MAIL_USERNAME")

mail = Mail(app)

# ---------- STRIPE ----------
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

PRICE_MAP = {
    "pro": os.getenv("STRIPE_PRO_PRICE_ID"),
    "business": os.getenv("STRIPE_BUSINESS_PRICE_ID"),
}

PLAN_LIMITS = {
    "free": 50,
    "pro": 5000,
    "business": 999999,
}

# ================== HELPERS ==================


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_file(path: str) -> str:
    ext = path.rsplit(".", 1)[1].lower()
    if ext == "txt":
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    if ext == "pdf":
        text_chunks = []
        reader = PdfReader(path)
        for page in reader.pages:
            text_chunks.append(page.extract_text() or "")
        return "\n".join(text_chunks)
    return ""


# ================== INIT ==================

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


app.register_blueprint(auth)

with app.app_context():
    db.create_all()

# ================== ROUTES ==================


@app.route("/")
def home():
    return redirect("/login")


@app.route("/integration")
@login_required
def integration():
    return render_template("integration.html")


# ---------- DASHBOARD ----------
@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    business = Business.query.filter_by(user_id=current_user.id).first()

    if request.method == "POST":
        name = request.form["name"]
        knowledge = request.form.get("knowledge", "")

        # -------- handle optional document upload --------
        file = request.files.get("doc")
        doc_text = ""
        if file and file.filename:
            if allowed_file(file.filename):
                filename = secure_filename(file.filename)
                save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                file.save(save_path)
                doc_text = extract_text_from_file(save_path)
            else:
                flash("❌ Only PDF and TXT files are allowed", "error")

        # combine manual knowledge + uploaded document text
        combined_knowledge = knowledge
        if doc_text:
            combined_knowledge += "\n\n# Document content\n" + doc_text

        if not business:
            business = Business(
                user_id=current_user.id,
                name=name,
                knowledge=combined_knowledge,
            )
            db.session.add(business)
            flash("✅ Business setup completed successfully!", "success")
        else:
            business.name = name
            business.knowledge = combined_knowledge
            flash("✅ Business information updated!", "success")

        db.session.commit()
        return redirect("/dashboard")

    return render_template(
        "dashboard.html",
        business=business,
        PLAN_LIMITS=PLAN_LIMITS,
    )


# ---------- CHAT UI ----------
@app.route("/chatbot", methods=["GET", "POST"])
@login_required
def chatbot():
    business = Business.query.filter_by(user_id=current_user.id).first()

    if not business:
        return jsonify({"reply": "⚠️ Setup business info first"})

    if request.method == "POST" and request.is_json:
        data = request.get_json(silent=True)
        user_msg = data.get("message")

        if not user_msg:
            return jsonify({"reply": "⚠️ Message missing"})

        reply = get_ai_reply(business.knowledge, user_msg)
        return jsonify({"reply": reply})

    return render_template("chat.html")


# ---------- API CHAT (WIDGET + API KEY) ----------
@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json()
    api_key = data.get("api_key")
    message = data.get("message")

    if not api_key or not isinstance(api_key, str):
        return {"reply": "Invalid API Key"}, 403

    business = Business.query.filter_by(api_key=api_key).first()

    if not business:
        return {"reply": "❌ Invalid API Key"}, 403

    user = User.query.get(business.user_id)

    if business.monthly_usage >= PLAN_LIMITS[user.plan]:
        return {"reply": "⚠️ Monthly limit reached. Upgrade your plan 🚀"}

    reply = get_ai_reply(business.knowledge, message)

    business.monthly_usage += 1
    db.session.commit()

    return {"reply": reply}


# ---------- CONTACT ----------
@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        try:
            msg = Message(
                subject="New Contact Form Message",
                recipients=[os.getenv("CONTACT_EMAIL") or os.getenv("MAIL_USERNAME")],
                body=f"""
Name: {request.form['name']}
Email: {request.form['email']}
Topic: {request.form.get('topic')}

Message:
{request.form['message']}
""",
            )
            mail.send(msg)
            return render_template(
                "contact.html", success="✅ Message sent!", error=None
            )
        except Exception as e:
            print(e)
            return render_template(
                "contact.html", success=None, error="❌ Failed to send"
            )

    return render_template("contact.html", success=None, error=None)


# ---------- PRICING ----------
@app.route("/pricing")
@login_required
def pricing():
    return render_template("pricing.html")


# ---------- STRIPE CHECKOUT ----------
@app.route("/subscribe/<plan>")
@login_required
def subscribe(plan):
    session = stripe.checkout.Session.create(
        customer_email=current_user.email,
        payment_method_types=["card"],
        line_items=[{"price": PRICE_MAP[plan], "quantity": 1}],
        mode="subscription",
        success_url="http://127.0.0.1:5000/billing/success",
        cancel_url="http://127.0.0.1:5000/pricing",
    )
    return redirect(session.url)


# ---------- STRIPE WEBHOOK ----------
@app.route("/stripe/webhook", methods=["POST"])
def stripe_webhook():
    if not STRIPE_WEBHOOK_SECRET:
        return "Webhook not configured", 503
    payload = request.data
    sig = request.headers.get("Stripe-Signature")

    try:
        event = stripe.Webhook.construct_event(payload, sig, STRIPE_WEBHOOK_SECRET)
    except Exception as e:
        return str(e), 400

    if event["type"] == "checkout.session.completed":
        session_obj = event["data"]["object"]
        user = User.query.filter_by(email=session_obj["customer_email"]).first()
        if user:
            user.plan = "pro"
            user.subscription_status = "active"
            db.session.commit()

    if event["type"] == "customer.subscription.deleted":
        sub = event["data"]["object"]
        user = User.query.filter_by(stripe_customer_id=sub["customer"]).first()
        if user:
            user.plan = "free"
            user.subscription_status = "cancelled"
            db.session.commit()

    return "", 200


@app.route("/billing/success")
@login_required
def billing_success():
    return render_template("success.html")


# ================== RUN ==================

if __name__ == "__main__":
    app.run(debug=False)
