from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from werkzeug.security import check_password_hash

from .database import get_db


class ValidationError(ValueError):
    pass


def authenticate(username, password):
    if not username or not password:
        raise ValidationError("Username and password are required.")
    customer = get_db().execute("SELECT * FROM customers WHERE username = ?", (username.strip(),)).fetchone()
    if customer is None or not check_password_hash(customer["password_hash"], password):
        raise ValidationError("Invalid username or password.")
    return customer


def get_account(customer_id):
    account = get_db().execute(
        "SELECT a.id, a.balance_cents, c.display_name FROM accounts a JOIN customers c ON c.id = a.customer_id WHERE a.customer_id = ?",
        (customer_id,),
    ).fetchone()
    if account is None:
        raise ValidationError("Account is unavailable.")
    return account


def parse_amount(raw_amount):
    try:
        amount = Decimal(str(raw_amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise ValidationError("Enter a valid positive amount.")
    if amount <= 0 or amount > Decimal("1000000.00"):
        raise ValidationError("Enter an amount between 0.01 and 1,000,000.00.")
    return int(amount * 100)


def perform_transaction(customer_id, kind, raw_amount):
    amount_cents = parse_amount(raw_amount)
    db = get_db()
    account = get_account(customer_id)
    try:
        if kind == "withdrawal" and account["balance_cents"] < amount_cents:
            raise ValidationError("Insufficient funds for this withdrawal.")
        change = amount_cents if kind == "deposit" else -amount_cents
        db.execute("UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?", (change, account["id"]))
        db.execute("INSERT INTO transactions (account_id, kind, amount_cents) VALUES (?, ?, ?)", (account["id"], kind, amount_cents))
        db.commit()
    except Exception:
        db.rollback()
        raise
    return get_account(customer_id)


def recent_transactions(customer_id):
    return get_db().execute(
        "SELECT t.kind, t.amount_cents, t.created_at FROM transactions t JOIN accounts a ON a.id = t.account_id WHERE a.customer_id = ? ORDER BY t.id DESC LIMIT 8",
        (customer_id,),
    ).fetchall()
