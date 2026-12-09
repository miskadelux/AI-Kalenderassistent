import logging

from flask import Blueprint, jsonify, request

from app.db import DatabaseError, execute, fetch_all, fetch_one
from app.serializers import serialize_data
from app.validators import (
    validate_date,
    validate_date_range,
    validate_description,
    validate_time,
    validate_time_range,
    validate_title,
)

logger = logging.getLogger(__name__)

events_bp = Blueprint(
    "events",
    __name__,
    url_prefix="/events"
)


@events_bp.route("", methods=["GET"])
def get_events():
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    try:
        if start_date is not None:
            start_date = validate_date(start_date, "start_date")

        if end_date is not None:
            end_date = validate_date(end_date, "end_date")

        validate_date_range(start_date, end_date)

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    sql = """
        SELECT *
        FROM events
    """

    conditions = []
    params = []

    if start_date is not None:
        conditions.append("event_date >= %s")
        params.append(start_date)

    if end_date is not None:
        conditions.append("event_date <= %s")
        params.append(end_date)

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += """
        ORDER BY event_date ASC, start_time ASC, id ASC
    """

    try:
        events = fetch_all(sql, params)
        return jsonify(serialize_data(events)), 200

    except DatabaseError:
        logger.exception("Kunde inte hämta händelser.")
        return jsonify({"error": "Databasen är tillfälligt otillgänglig."}), 503

@events_bp.route("", methods=["POST"])
def create_event():
    if not request.is_json:
        return jsonify({
            "error": "Content-Type måste vara application/json."
        }), 415

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Förfrågan måste innehålla ett JSON-objekt."
        }), 400

    allowed_fields = {
        "title",
        "description",
        "event_date",
        "start_time",
        "end_time",
    }

    unknown_fields = set(data) - allowed_fields

    if unknown_fields:
        return jsonify({
            "error": "Förfrågan innehåller otillåtna fält: "
            + ", ".join(sorted(unknown_fields))
        }), 400

    required_fields = {
        "title",
        "event_date",
        "start_time",
        "end_time",
    }

    missing_fields = required_fields - set(data)

    if missing_fields:
        return jsonify({
            "error": "Obligatoriska fält saknas: "
            + ", ".join(sorted(missing_fields))
        }), 400

    try:
        title = validate_title(data["title"])
        description = validate_description(data.get("description"))
        event_date = validate_date(data["event_date"], "event_date")
        start_time = validate_time(data["start_time"], "start_time")
        end_time = validate_time(data["end_time"], "end_time")

        validate_time_range(start_time, end_time)


    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400

    sql = """
        INSERT INTO events (
            title,
            description,
            event_date,
            start_time,
            end_time
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    try:
        result = execute(
            sql,
            (
                title,
                description,
                event_date,
                start_time,
                end_time
            ),
        )

        event = fetch_one(
            """
            SELECT *
            FROM events
            WHERE id = %s
            """,
            (result["lastrowid"],),
        )

        if event is None:
            logger.error(
                "Kunde inte hämta nyskapad händelse med ID %s.",
                result["lastrowid"],
            )
            return jsonify({
                "error": "Händelsen skapades men kunde inte hämtas."
            }), 500

        response = jsonify(serialize_data(event))
        response.status_code = 201
        response.headers["Location"] = f"/events/{result['lastrowid']}"

        return response

    except DatabaseError:
        logger.exception("Kunde inte skapa händelse.")
        return jsonify({
            "error": "Databasen är tillfälligt otillgänglig."
        }), 503



@events_bp.route("/<int:event_id>", methods=["GET"])
def get_event(event_id):
    sql = """
        SELECT *
        FROM events
        WHERE id = %s
    """

    try:
        event = fetch_one(sql, (event_id,))

        if event is None:
            return jsonify({"error": "Händelsen hittades inte."}), 404

        return jsonify(serialize_data(event)), 200

    except DatabaseError:
        logger.exception("Kunde inte hämta händelse med ID %s.", event_id)
        return jsonify({"error": "Databasen är tillfälligt otillgänglig."}), 503