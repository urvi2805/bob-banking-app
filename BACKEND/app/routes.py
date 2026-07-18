import secrets
from functools import wraps

from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for

from .services import ValidationError, authenticate, get_account, perform_transaction, recent_transactions

bp = Blueprint("banking", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "customer_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("banking.login"))
        return view(*args, **kwargs)
    return wrapped


def csrf_valid():
    return request.form.get("csrf_token") and secrets.compare_digest(request.form["csrf_token"], session.get("csrf_token", ""))


@bp.get("/")
def home():
    return redirect(url_for("banking.dashboard" if "customer_id" in session else "banking.login"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            customer = authenticate(request.form.get("username", ""), request.form.get("password", ""))
            session.clear()
            session["customer_id"] = customer["id"]
            session["csrf_token"] = secrets.token_urlsafe(32)
            return redirect(url_for("banking.dashboard"))
        except ValidationError as error:
            flash(str(error), "danger")
    return render_template("login.html")


@bp.get("/dashboard")
@login_required
def dashboard():
    customer_id = session["customer_id"]
    return render_template("dashboard.html", account=get_account(customer_id), transactions=recent_transactions(customer_id), csrf_token=session["csrf_token"])


@bp.post("/transactions/<kind>")
@login_required
def transaction(kind):
    if kind not in {"deposit", "withdrawal"}:
        return redirect(url_for("banking.dashboard"))
    if not csrf_valid():
        flash("Your session form has expired. Please try again.", "danger")
        return redirect(url_for("banking.dashboard"))
    try:
        perform_transaction(session["customer_id"], kind, request.form.get("amount"))
        flash(f"{kind.title()} completed successfully.", "success")
    except ValidationError as error:
        flash(str(error), "danger")
    return redirect(url_for("banking.dashboard"))


@bp.post("/logout")
@login_required
def logout():
    if csrf_valid():
        session.clear()
        flash("You have been logged out.", "success")
    return redirect(url_for("banking.login"))


@bp.get("/api/account")
@login_required
def account_api():
    account = get_account(session["customer_id"])
    return jsonify({"display_name": account["display_name"], "balance_cents": account["balance_cents"]})
