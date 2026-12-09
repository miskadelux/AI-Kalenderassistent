import sys
from datetime import date, time
from pathlib import Path
from unittest.mock import patch

from app.validators import (
    validate_description,
    validate_time,
    validate_time_range,
    validate_title,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import pytest

from app import create_app
from app.db import DatabaseError


@pytest.fixture
def app():
    app = create_app()
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app):
    return app.test_client()



def test_get_events_returns_list(client):
    expected_events = [
        {
            "id": 1,
            "title": "Testmöte",
            "event_date": "2026-11-15",
            "start_time": "10:00:00",
            "end_time": "11:00:00",
            "description": None,
            "status": "not_done",
            "created_at": "2026-11-10T10:00:00"
        }
    ]

    with patch(
        "app.routes.events.fetch_all",
        return_value=expected_events
    ):
        response = client.get("/events")

    assert response.status_code == 200
    assert response.get_json() == expected_events


def test_get_events_returns_empty_list(client):
    with patch(
        "app.routes.events.fetch_all",
        return_value=[]
    ):
        response = client.get("/events")

    assert response.status_code == 200
    assert response.get_json() == []




def test_get_events_uses_correct_sort_order(client):
    with patch(
        "app.routes.events.fetch_all",
        return_value=[]
    ) as mock_fetch_all:
        response = client.get("/events")

    assert response.status_code == 200

    sql = mock_fetch_all.call_args.args[0]

    assert "ORDER BY event_date ASC, start_time ASC, id ASC" in sql



def test_get_events_filters_by_start_date(client):
    with patch(
        "app.routes.events.fetch_all",
        return_value=[]
    ) as mock_fetch_all:
        response = client.get("/events?start_date=2026-11-12")

    assert response.status_code == 200

    sql, params = mock_fetch_all.call_args.args

    assert "event_date >= %s" in sql
    assert params == [date(2026, 11, 12)]



def test_get_events_filters_by_end_date(client):
    with patch(
        "app.routes.events.fetch_all",
        return_value=[]
    ) as mock_fetch_all:
        response = client.get("/events?end_date=2026-11-20")

    assert response.status_code == 200

    sql, params = mock_fetch_all.call_args.args

    assert "event_date <= %s" in sql
    assert params == [date(2026, 11, 20)]



def test_get_events_filters_by_date_range(client):
    with patch(
        "app.routes.events.fetch_all",
        return_value=[]
    ) as mock_fetch_all:
        response = client.get(
            "/events?start_date=2026-11-10&end_date=2026-11-20"
        )

    assert response.status_code == 200

    sql, params = mock_fetch_all.call_args.args

    assert "event_date >= %s" in sql
    assert "event_date <= %s" in sql
    assert params == [
        date(2026, 11, 10),
        date(2026, 11, 20)
    ]



def test_get_events_rejects_invalid_date(client):
    response = client.get("/events?start_date=2026-13-01")

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "Parameter start_date innehåller ett ogiltigt datum."
    }


def test_get_events_rejects_invalid_date_range(client):
    response = client.get(
        "/events?start_date=2026-11-30&end_date=2026-11-01"
    )

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "start_date får inte vara senare än end_date."
    }

def test_get_events_handles_database_error(client):
    with patch(
        "app.routes.events.fetch_all",
        side_effect=DatabaseError("Testfel")
    ):
        response = client.get("/events")

    assert response.status_code == 503
    assert response.get_json() == {
        "error": "Databasen är tillfälligt otillgänglig."
    }

def test_get_event_returns_event(client):
    expected_event = {
        "id": 8,
        "title": "Testmöte API",
        "description": "Test av GET-endpoints",
        "event_date": "2026-11-15",
        "start_time": "10:00:00",
        "end_time": "11:00:00",
        "status": "not_done",
        "created_at": "2026-11-10T21:24:26"
    }

    with patch(
        "app.routes.events.fetch_one",
        return_value=expected_event
    ):
        response = client.get("/events/8")

    assert response.status_code == 200


def test_get_event_returns_404_when_not_found(client):
    with patch(
        "app.routes.events.fetch_one",
        return_value=None
    ):
        response = client.get("/events/999999")

    assert response.status_code == 404
    assert response.get_json() == {
        "error": "Händelsen hittades inte."
    }


def test_get_event_handles_database_error(client):
    with patch(
        "app.routes.events.fetch_one",
        side_effect=DatabaseError("Testfel")
    ):
        response = client.get("/events/8")

    assert response.status_code == 503
    assert response.get_json() == {
        "error": "Databasen är tillfälligt otillgänglig."
    }

def test_create_event_returns_created_event(client):
    created_event = {
        "id": 15,
        "title": "Projektmöte",
        "description": "Planering av projektet",
        "event_date": "2026-12-15",
        "start_time": "10:00:00",
        "end_time": "11:00:00",
        "status": "not_done",
        "created_at": "2026-12-09T20:00:00",
    }

    with (
        patch(
            "app.routes.events.execute",
            return_value={"lastrowid": 15, "rowcount": 1},
        ) as mock_execute,
        patch(
            "app.routes.events.fetch_one",
            return_value=created_event,
        ) as mock_fetch_one,
    ):
        response = client.post(
            "/events",
            json={
                "title": "  Projektmöte  ",
                "description": "  Planering av projektet  ",
                "event_date": "2026-12-15",
                "start_time": "10:00",
                "end_time": "11:00",
            },
        )

    assert response.status_code == 201
    assert response.is_json
    assert response.get_json() == created_event
    assert response.headers["Location"] == "/events/15"

    sql, params = mock_execute.call_args.args

    assert "INSERT INTO events" in sql

    mock_fetch_one.assert_called_once()


def test_create_event_rejects_status(client):
    response = client.post(
        "/events",
        json={
            "title": "Avslutat möte",
            "event_date": "2026-12-15",
            "start_time": "10:00",
            "end_time": "11:00",
            "status": "done",
        },
    )

    assert response.status_code == 400
    assert "status" in response.json["error"]

def test_unknown_route_returns_json_404(client):
    response = client.get("/does-not-exist")

    assert response.status_code == 404
    assert response.is_json
    assert response.get_json() == {
        "error": "Resursen hittades inte."
    }


@pytest.mark.parametrize(
    "value, expected",
    [
        ("09:00", "09:00:00"),
        ("10:15", "10:15:00"),
        ("14:30", "14:30:00"),
        ("23:45", "23:45:00"),
        ("10:30:00", "10:30:00"),
    ],
)
def test_validate_time_accepts_valid_times(value, expected):
    assert str(validate_time(value, "start_time")) == expected


@pytest.mark.parametrize(
    "value",
    [
        "9:00",
        "10:10",
        "10:30:15",
        "25:00",
        "invalid",
        "",
        None,
    ],
)
def test_validate_time_rejects_invalid_times(value):
    with pytest.raises((ValueError, TypeError)):
        validate_time(value, "start_time")


def test_validate_time_range_accepts_valid_range():
    start_time = validate_time("09:00", "start_time")
    end_time = validate_time("10:00", "end_time")

    validate_time_range(start_time, end_time)


@pytest.mark.parametrize(
    "start, end",
    [
        ("10:00", "10:00"),
        ("11:00", "10:00"),
    ],
)
def test_validate_time_range_rejects_invalid_range(start, end):
    start_time = validate_time(start, "start_time")
    end_time = validate_time(end, "end_time")

    with pytest.raises(ValueError):
        validate_time_range(start_time, end_time)



@pytest.mark.parametrize(
    "value, expected",
    [
        ("Möte", "Möte"),
        ("  Projektmöte  ", "Projektmöte"),
    ],
)
def test_validate_title_accepts_valid_title(value, expected):
    assert validate_title(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        None,
        123,
        "A" * 256,
    ],
)
def test_validate_title_rejects_invalid_title(value):
    with pytest.raises((ValueError, TypeError)):
        validate_title(value)


def test_validate_description_accepts_valid_description():
    assert validate_description("  Projektbeskrivning  ") == (
        "Projektbeskrivning"
    )


@pytest.mark.parametrize(
    "value",
    [
        None,
        "",
        "   ",
    ],
)
def test_validate_description_returns_none_for_empty_values(value):
    assert validate_description(value) is None


@pytest.mark.parametrize(
    "value",
    [
        123,
        "A" * 5001,
    ],
)
def test_validate_description_rejects_invalid_description(value):
    with pytest.raises((ValueError, TypeError)):
        validate_description(value)


def test_create_event_rejects_non_json_request(client):
    response = client.post(
        "/events",
        data="title=Projektmöte",
        content_type="application/x-www-form-urlencoded",
    )

    assert response.status_code == 415
    assert response.is_json
    assert response.get_json() == {
        "error": "Content-Type måste vara application/json."
    }


def test_create_event_rejects_malformed_json(client):
    response = client.post(
        "/events",
        data='{"title": "Projektmöte"',
        content_type="application/json",
    )

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json() == {
        "error": "Förfrågan måste innehålla ett JSON-objekt."
    }

def test_create_event_rejects_non_object_json(client):
    response = client.post(
        "/events",
        json=["Projektmöte"],
    )

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json() == {
        "error": "Förfrågan måste innehålla ett JSON-objekt."
    }


def test_create_event_rejects_missing_required_fields(client):
    response = client.post(
        "/events",
        json={
            "title": "Projektmöte",
        },
    )

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json() == {
        "error": (
            "Obligatoriska fält saknas: "
            "end_time, event_date, start_time"
        )
    }


@pytest.mark.parametrize(
    "extra_field",
    [
        {"id": 123},
        {"created_at": "2026-12-09T20:00:00"},
    ],
)
def test_create_event_rejects_forbidden_fields(client, extra_field):
    payload = {
        "title": "Projektmöte",
        "event_date": "2026-12-15",
        "start_time": "10:00",
        "end_time": "11:00",
        **extra_field,
    }

    response = client.post("/events", json=payload)

    assert response.status_code == 400
    assert response.is_json
    assert "otillåtna fält" in response.get_json()["error"]


def test_create_event_rejects_invalid_date(client):
    with patch("app.routes.events.execute") as mock_execute:
        response = client.post(
            "/events",
            json={
                "title": "Projektmöte",
                "event_date": "2026-02-30",
                "start_time": "10:00",
                "end_time": "11:00",
            },
        )

    assert response.status_code == 400
    assert response.is_json
    assert mock_execute.call_count == 0


def test_create_event_rejects_invalid_time_range(client):
    with patch("app.routes.events.execute") as mock_execute:
        response = client.post(
            "/events",
            json={
                "title": "Projektmöte",
                "event_date": "2026-12-15",
                "start_time": "11:00",
                "end_time": "10:00",
            },
        )

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json() == {
        "error": "end_time måste vara senare än start_time."
    }
    mock_execute.assert_not_called()


def test_create_event_rejects_empty_title(client):
    with patch("app.routes.events.execute") as mock_execute:
        response = client.post(
            "/events",
            json={
                "title": "   ",
                "event_date": "2026-12-15",
                "start_time": "10:00",
                "end_time": "11:00",
            },
        )

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json() == {
        "error": "Titeln får inte vara tom."
    }
    mock_execute.assert_not_called()


def test_create_event_rejects_invalid_status(client):
    with patch("app.routes.events.execute") as mock_execute:
        response = client.post(
            "/events",
            json={
                "title": "Projektmöte",
                "event_date": "2026-12-15",
                "start_time": "10:00",
                "end_time": "11:00",
                "status": "pending",
            },
        )

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json() == {
        "error": "Förfrågan innehåller otillåtna fält: status"
    }
    mock_execute.assert_not_called()

def test_create_event_handles_database_error(client):
    with patch(
        "app.routes.events.execute",
        side_effect=DatabaseError("Testfel"),
    ):
        response = client.post(
            "/events",
            json={
                "title": "Projektmöte",
                "event_date": "2026-12-15",
                "start_time": "10:00",
                "end_time": "11:00",
            },
        )

    assert response.status_code == 503
    assert response.is_json
    assert response.get_json() == {
        "error": "Databasen är tillfälligt otillgänglig."
    }


def test_create_event_rejects_description_too_long(client):
    with patch("app.routes.events.execute") as mock_execute:
        response = client.post(
            "/events",
            json={
                "title": "Projektmöte",
                "description": "A" * 5001,
                "event_date": "2026-12-15",
                "start_time": "10:00",
                "end_time": "11:00",
            },
        )

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json() == {
        "error": "Beskrivningen får innehålla högst 5000 tecken."
    }
    mock_execute.assert_not_called()

def test_create_event_rejects_title_too_long(client):
    with patch("app.routes.events.execute") as mock_execute:
        response = client.post(
            "/events",
            json={
                "title": "A" * 256,
                "event_date": "2026-12-15",
                "start_time": "10:00",
                "end_time": "11:00",
            },
        )

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json() == {
        "error": "Titeln får innehålla högst 255 tecken."
    }
    mock_execute.assert_not_called()


def test_create_event_handles_missing_created_event(client):
    with (
        patch(
            "app.routes.events.execute",
            return_value={"lastrowid": 17, "rowcount": 1},
        ),
        patch(
            "app.routes.events.fetch_one",
            return_value=None,
        ),
    ):
        response = client.post(
            "/events",
            json={
                "title": "Projektmöte",
                "event_date": "2026-12-15",
                "start_time": "10:00",
                "end_time": "11:00",
            },
        )

    assert response.status_code == 500
    assert response.is_json
    assert response.get_json() == {
        "error": "Händelsen skapades men kunde inte hämtas."
    }