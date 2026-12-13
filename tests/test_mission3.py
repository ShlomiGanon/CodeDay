"""Mission 3 tests - view and cancel bookings.  Run: python -m pytest -q"""
import json
from datetime import datetime

import pytest

from Booking import Booking
from BookingManager import (AlreadyCancelled, BookingInPast, BookingManager,
                            BookingNotFound, NotYourBooking)

NOW = datetime(2026, 12, 13, 9, 0)
HALA = "111111111"
DANA = "222222222"

SEED = [
    {"id": "b1", "user_id": HALA, "building": "1", "room": "101", "date": "2026-12-20",
     "start": "10:00", "end": "12:00", "participants": 3, "status": "active"},
    {"id": "b2", "user_id": HALA, "building": "2", "room": "101", "date": "2026-12-15",
     "start": "14:00", "end": "15:00", "participants": 2, "status": "active"},
    {"id": "b3", "user_id": HALA, "building": "1", "room": "102", "date": "2026-12-16",
     "start": "08:00", "end": "09:00", "participants": 1, "status": "cancelled"},
    {"id": "b4", "user_id": DANA, "building": "1", "room": "101", "date": "2026-12-21",
     "start": "10:00", "end": "11:00", "participants": 4, "status": "active"},
    {"id": "b5", "user_id": HALA, "building": "1", "room": "103", "date": "2026-12-10",
     "start": "10:00", "end": "11:00", "participants": 2, "status": "active"},
]


@pytest.fixture
def path(tmp_path):
    p = tmp_path / "bookings.json"
    p.write_text(json.dumps(SEED), encoding="utf-8")
    return str(p)


@pytest.fixture
def manager(path):
    return BookingManager(path, Now=lambda: NOW)


def ids(bookings):
    return [b.BookingId for b in bookings]


# ---------- view ----------

def test_user_sees_only_her_active_bookings_sorted(manager):
    assert ids(manager.GetUserBookings(HALA)) == ["b5", "b2", "b1"]


def test_include_cancelled(manager):
    assert "b3" in ids(manager.GetUserBookings(HALA, IncludeCancelled=True))


def test_user_without_bookings(manager):
    assert manager.GetUserBookings("000000000") == []


# ---------- cancel: success ----------

def test_cancel_own_booking(manager):
    manager.CancelBooking(HALA, "b1")
    assert "b1" not in ids(manager.GetUserBookings(HALA))


def test_cancel_is_saved_after_restart(manager, path):
    manager.CancelBooking(HALA, "b1")
    fresh = BookingManager(path, Now=lambda: NOW)
    assert "b1" not in ids(fresh.GetUserBookings(HALA))


def test_cancel_calls_waitlist_hook(path):
    freed = []
    BookingManager(path, OnCancel=freed.append, Now=lambda: NOW).CancelBooking(HALA, "b2")
    assert freed[0].BookingId == "b2"


def test_cancelled_booking_no_longer_blocks_room(manager, path):
    manager.CancelBooking(HALA, "b1")
    new = Booking("b9", DANA, "1", "101", "2026-12-20", "10:00", "12:00", 2)
    active = [b for b in BookingManager(path).GetUserBookings(HALA)]
    assert not any(b.OverlapsWith(new) for b in active)


# ---------- cancel: rejected, nothing changes ----------

@pytest.mark.parametrize("booking_id, error", [
    ("nope", BookingNotFound),
    ("b4", NotYourBooking),
    ("b3", AlreadyCancelled),
    ("b5", BookingInPast),
])
def test_rejected_cancel_changes_nothing(manager, path, booking_id, error):
    before = open(path, encoding="utf-8").read()
    with pytest.raises(error):
        manager.CancelBooking(HALA, booking_id)
    assert open(path, encoding="utf-8").read() == before


# ---------- Booking class ----------

def test_overlap_rules():
    a = Booking("x", HALA, "1", "101", "2026-12-20", "10:00", "12:00", 2)
    assert a.OverlapsWith(Booking("y", DANA, "1", "101", "2026-12-20", "11:00", "13:00", 2))
    assert not a.OverlapsWith(Booking("y", DANA, "1", "101", "2026-12-20", "12:00", "13:00", 2))
    assert not a.OverlapsWith(Booking("y", DANA, "2", "101", "2026-12-20", "10:00", "12:00", 2))
