from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(
        db.String(150),
        unique=True,
        nullable=False,
        index=True
    )

    password = db.Column(
        db.String(150),
        nullable=False
    )

    # -------- Stripe Subscription Fields --------
    stripe_customer_id = db.Column(
        db.String(100),
        unique=True,
        nullable=True
    )

    subscription_status = db.Column(
        db.String(50),
        nullable=False,
        default="inactive"
    )  # active | inactive | canceled | past_due

    plan = db.Column(
        db.String(50),
        nullable=False,
        default="free"
    )  # free | pro | enterprise

    # -------- Relationship --------
    businesses = db.relationship(
        "Business",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )


class Business(db.Model):
    __tablename__ = "businesses"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    name = db.Column(
        db.String(150),
        nullable=False
    )

    knowledge = db.Column(
        db.Text,
        nullable=True
    )

    # -------- SaaS Usage Tracking --------
    monthly_usage = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    # -------- API Access (Optional but Professional) --------
    api_key = db.Column(
        db.String(100),
        unique=True,
        nullable=True
    )
