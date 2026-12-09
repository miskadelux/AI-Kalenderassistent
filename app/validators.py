
import re
from datetime import date, time


def validate_date(value, parameter_name):
    """
    Validate a date string using the exact YYYY-MM-DD format.

    Returns:
        date: The validated date.

    Raises:
        ValueError: If the value does not match YYYY-MM-DD
                    or represents an invalid date.
    """
    if not isinstance(value, str):
        raise TypeError(f"Parameter {parameter_name} måste vara ett datum.")

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(
            f"Parameter {parameter_name} måste ha formatet YYYY-MM-DD."
        )

    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(
            f"Parameter {parameter_name} innehåller ett ogiltigt datum."
        ) from None



def validate_date_range(start_date, end_date):
    """
    Validate that the start date is not later than the end date.

    Raises:
        ValueError: If start_date is later than end_date.
    """
    if start_date is not None and end_date is not None and start_date > end_date:
        raise ValueError(
            "start_date får inte vara senare än end_date."
        )


def validate_time(value, parameter_name):
    """
    Validate a time string using HH:MM or HH:MM:SS format.

    Returns:
        time: The validated time.

    Raises:
        ValueError: If the value is invalid or not on a 15-minute interval.
    """
    if not isinstance(value, str):
        raise TypeError(
            f"{parameter_name} måste vara en tid."
        )

    if not re.fullmatch(r"\d{2}:\d{2}(:\d{2})?", value):
        raise ValueError(
            f"{parameter_name} måste ha formatet HH:MM eller HH:MM:SS."
        )

    try:
        validated_time = time.fromisoformat(value)
    except ValueError:
        raise ValueError(
            f"{parameter_name} innehåller en ogiltig tid."
        ) from None

    if validated_time.minute % 15 != 0 or validated_time.second != 0:
        raise ValueError(
            f"{parameter_name} måste vara i intervaller om 15 minuter."
        )

    return validated_time


def validate_time_range(start_time, end_time):
    """
    Validate that end_time is later than start_time.

    Raises:
        ValueError: If end_time is not later than start_time.
    """
    if start_time >= end_time:
        raise ValueError(
            "end_time måste vara senare än start_time."
        )


def validate_title(value):
    """
    Validate and normalize an event title.
    """
    if not isinstance(value, str):
        raise TypeError("Titeln måste vara en text.")

    title = value.strip()

    if not title:
        raise ValueError("Titeln får inte vara tom.")

    if len(title) > 255:
        raise ValueError("Titeln får innehålla högst 255 tecken.")

    return title


def validate_description(value):
    """
    Validate and normalize an optional event description.
    """
    if value is None:
        return None

    if not isinstance(value, str):
        raise TypeError("Beskrivningen måste vara en text.")

    description = value.strip()

    if not description:
        return None

    if len(description) > 5000:
        raise ValueError(
            "Beskrivningen får innehålla högst 5000 tecken."
        )

    return description