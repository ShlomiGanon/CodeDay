from datetime import date, time
from uuid import UUID

import pytest

from ClassRoom import ClassRoom


DAY = date(2026, 12, 20)
OTHER_DAY = date(2026, 12, 21)
OPEN_HOURS = (time(8, 0), time(16, 0))


@pytest.fixture
def room():
    """Room 101, capacity 10, open 08:00-16:00 on DAY."""
    return ClassRoom(available_slots={DAY: OPEN_HOURS}, room_capacity=10, room_number=101)


@pytest.fixture
def two_day_room():
    """Room open 08:00-16:00 on both DAY and OTHER_DAY."""
    return ClassRoom(
        available_slots={DAY: OPEN_HOURS, OTHER_DAY: OPEN_HOURS},
        room_capacity=10,
        room_number=102,
    )


@pytest.fixture
def booked_room(room):
    """Room with an existing reservation 10:00-12:00 on DAY."""
    assert room.reserve_room(DAY, time(10, 0), time(12, 0), 2) is not None
    return room


# ---------------------------------------------------------------- _is_room_available

@pytest.mark.parametrize("start, end", [
    (time(9, 0), time(10, 0)),    # inside open hours
    (time(8, 0), time(16, 0)),    # exactly the open hours
    (time(8, 0), time(9, 0)),     # starts at opening
    (time(15, 0), time(16, 0)),   # ends at closing
])
def test_is_room_available_within_open_hours(room, start, end):
    assert room._is_room_available(DAY, start, end) is True


@pytest.mark.parametrize("start, end", [
    (time(7, 0), time(9, 0)),     # starts before opening
    (time(15, 0), time(17, 0)),   # ends after closing
    (time(6, 0), time(7, 0)),     # entirely before opening
    (time(10, 0), time(10, 0)),   # zero length
    (time(11, 0), time(10, 0)),   # start after end
])
def test_is_room_available_rejects_bad_times(room, start, end):
    assert room._is_room_available(DAY, start, end) is False


def test_is_room_available_rejects_date_without_slot(room):
    assert room._is_room_available(OTHER_DAY, time(9, 0), time(10, 0)) is False


@pytest.mark.parametrize("start, end", [
    (time(11, 0), time(13, 0)),   # overlaps the end
    (time(9, 0), time(11, 0)),    # overlaps the start
    (time(10, 30), time(11, 30)), # inside the reservation
    (time(9, 0), time(13, 0)),    # covers the reservation
    (time(10, 0), time(12, 0)),   # identical
])
def test_is_room_available_rejects_overlap(booked_room, start, end):
    assert booked_room._is_room_available(DAY, start, end) is False


@pytest.mark.parametrize("start, end", [
    (time(12, 0), time(13, 0)),   # right after
    (time(9, 0), time(10, 0)),    # right before
])
def test_is_room_available_allows_adjacent(booked_room, start, end):
    assert booked_room._is_room_available(DAY, start, end) is True


def test_is_room_available_ignores_other_day_reservations(two_day_room):
    two_day_room.reserve_room(OTHER_DAY, time(10, 0), time(12, 0), 2)
    assert two_day_room._is_room_available(DAY, time(10, 0), time(12, 0)) is True


# ---------------------------------------------------------------- reserve_room

def test_reserve_room_returns_uuid_code(room):
    code = room.reserve_room(DAY, time(9, 0), time(10, 0), 5)
    assert isinstance(code, str)
    UUID(code)  # raises ValueError if not a valid UUID


def test_reserve_room_stores_reservation(room):
    code = room.reserve_room(DAY, time(9, 0), time(10, 0), 5)
    assert room._reservations[DAY] == [(time(9, 0), time(10, 0), 5, code)]


@pytest.mark.parametrize("students", [1, 5, 10])
def test_reserve_room_accepts_valid_student_count(room, students):
    assert room.reserve_room(DAY, time(9, 0), time(10, 0), students) is not None


@pytest.mark.parametrize("students", [0, -1, 11])
def test_reserve_room_rejects_invalid_student_count(room, students):
    assert room.reserve_room(DAY, time(9, 0), time(10, 0), students) is None
    assert DAY not in room._reservations


def test_reserve_room_rejects_date_without_slot(room):
    assert room.reserve_room(OTHER_DAY, time(9, 0), time(10, 0), 2) is None


def test_reserve_room_rejects_time_outside_open_hours(room):
    assert room.reserve_room(DAY, time(15, 0), time(17, 0), 2) is None


def test_reserve_room_rejects_overlapping_reservation(booked_room):
    assert booked_room.reserve_room(DAY, time(11, 0), time(13, 0), 2) is None
    assert len(booked_room._reservations[DAY]) == 1


def test_reserve_room_allows_back_to_back(booked_room):
    code = booked_room.reserve_room(DAY, time(12, 0), time(13, 0), 2)
    assert code is not None
    assert len(booked_room._reservations[DAY]) == 2


def test_reserve_room_codes_are_unique(booked_room):
    first_code = booked_room._reservations[DAY][0][3]
    second_code = booked_room.reserve_room(DAY, time(13, 0), time(14, 0), 2)
    assert second_code != first_code


def test_reserve_room_same_time_different_days(two_day_room):
    assert two_day_room.reserve_room(DAY, time(10, 0), time(12, 0), 2) is not None
    assert two_day_room.reserve_room(OTHER_DAY, time(10, 0), time(12, 0), 2) is not None
