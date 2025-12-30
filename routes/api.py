from flask import Blueprint, request, abort, jsonify
from models import db, Event, Account
from logging_config import logger

api = Blueprint("api", __name__)

# ---------- Events API ----------
@api.route("/events", methods=["GET", "POST"])
@api.route("/events/<int:event_id>", methods=["GET", "PUT"])
def events(event_id=None):

    if request.method == "GET":
        if event_id:
            logger.info(f"GET /api/events/{event_id} requested")
            event = Event.query.get(event_id)
            if not event:
                logger.warning(f"Event not found: {event_id}")
                abort(404)
            return jsonify({
                "id": event.id,
                "account_id": event.account_id,
                "payload": event.payload,
            })
        else:
            logger.info("GET /api/events requested (all)")
            events = Event.query.all()
            return jsonify([
                {
                    "id": e.id,
                    "account_id": e.account_id,
                    "payload": e.payload,
                } for e in events
            ])

    data = request.get_json(silent=True)
    if not data:
        logger.warning("Empty JSON received on /api/events")
        abort(400)

    if request.method == "POST":
        logger.info("POST /api/events called")
        event = Event(
            account_id=data.get("account_id"),
            payload=data.get("payload"),
        )
        try:
            db.session.add(event)
            db.session.commit()
            logger.info(f"Event created via API: {event.id}")
            return jsonify({"id": event.id}), 201
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to create event via API: {e}")
            abort(500)

    if request.method == "PUT":
        if not event_id:
            logger.warning("PUT called without event_id")
            abort(400)
        logger.info(f"PUT /api/events/{event_id} called")
        event = Event.query.get(event_id)
        if not event:
            logger.warning(f"Event not found for PUT: {event_id}")
            abort(404)
        if "account_id" in data:
            event.account_id = data["account_id"]
        if "payload" in data:
            event.payload = data["payload"]
        try:
            db.session.commit()
            logger.info(f"Event updated via API: {event.id}")
            return jsonify({"id": event.id}), 200
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to update event via API: {e}")
            abort(500)


# ---------- Accounts API ----------
@api.route("/accounts", methods=["GET", "POST"])
@api.route("/accounts/<int:account_id>", methods=["GET", "PUT"])
def accounts(account_id=None):

    if request.method == "GET":
        if account_id:
            logger.info(f"GET /api/accounts/{account_id} requested")
            account = Account.query.get(account_id)
            if not account:
                logger.warning(f"Account not found: {account_id}")
                abort(404)
            return jsonify({
                "id": account.id,
                "email": account.email,
                "is_active": account.is_active,
            })
        else:
            logger.info("GET /api/accounts requested (all)")
            accounts = Account.query.all()
            return jsonify([
                {
                    "id": a.id,
                    "email": a.email,
                    "is_active": a.is_active,
                } for a in accounts
            ])

    data = request.get_json(silent=True)
    if not data:
        logger.warning("Empty JSON received on /api/accounts")
        abort(400)

    if request.method == "POST":
        logger.info("POST /api/accounts called")
        if "email" not in data:
            logger.warning("POST /api/accounts missing 'email'")
            abort(400)
        account = Account(
            email=data["email"],
            is_active=data.get("is_active", True)
        )
        try:
            db.session.add(account)
            db.session.commit()
            logger.info(f"Account created via API: {account.id}")
            return jsonify({"id": account.id}), 201
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to create account via API: {e}")
            abort(500)

    if request.method == "PUT":
        if not account_id:
            logger.warning("PUT called without account_id")
            abort(400)
        logger.info(f"PUT /api/accounts/{account_id} called")
        account = Account.query.get(account_id)
        if not account:
            logger.warning(f"Account not found for PUT: {account_id}")
            abort(404)
        if "email" in data:
            account.email = data["email"]
        if "is_active" in data:
            account.is_active = data["is_active"]
        try:
            db.session.commit()
            logger.info(f"Account updated via API: {account.id}")
            return jsonify({"id": account.id}), 200
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to update account via API: {e}")
            abort(500)
