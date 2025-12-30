from flask import Blueprint, request, abort, jsonify, current_app
from models import db, Event, Account
from logging_config import logger

webhooks = Blueprint("webhooks", __name__)


# ---------- Event Webhook (POST + Auth) ----------
@webhooks.route("/event", methods=["POST"])
def receive_event():
    logger.info("POST /webhooks/event called")

    auth_header = request.headers.get("Authorization")
    expected_key = current_app.config["WEBHOOK_API_KEY"]

    if auth_header != f"Bearer {expected_key}":
        logger.warning("Unauthorized POST to /webhooks/event")
        abort(401)

    data = request.get_json(silent=True)
    if not data:
        logger.warning("Invalid JSON received on /webhooks/event")
        return jsonify({"error": "Invalid JSON"}), 400

    event = Event(
        account_id=data.get("account_id"),
        payload=data.get("payload"),
    )

    try:
        db.session.add(event)
        db.session.commit()
        logger.info(f"Event created: {event.id}")
        return jsonify({"status": "accepted", "event_id": event.id}), 202
    except Exception as e:
        db.session.rollback()
        logger.error(f"Failed to create event: {e}")
        return jsonify({"error": "Database error"}), 500


# ---------- Account Webhook (POST only, no auth) ----------
@webhooks.route("/account", methods=["POST"])
def receive_account():
    logger.info("POST /webhooks/account called")

    data = request.get_json(silent=True)
    if not data:
        logger.warning("Invalid JSON received on /webhooks/account")
        return jsonify({"error": "Invalid JSON"}), 400

    if "email" not in data:
        logger.warning("Missing 'email' field on /webhooks/account")
        return jsonify({"error": "Missing 'email' field"}), 400

    account = Account(
        email=data["email"],
        is_active=data.get("is_active", True)
    )

    try:
        db.session.add(account)
        db.session.commit()
        logger.info(f"Account created: {account.id}")
        return jsonify({"status": "accepted", "account_id": account.id}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Failed to create account: {e}")
        return jsonify({"error": "Database error"}), 500
