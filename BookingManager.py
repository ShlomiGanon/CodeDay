"""
Mission 3 - view and cancel bookings.

Bookings are saved in data/bookings.json, so they stay after a restart.
"""
import json
import os
import tempfile
import threading
from datetime import datetime

from Booking import CANCELLED, Booking


class BookingNotFound(Exception):
    pass


class NotYourBooking(Exception):
    pass


class AlreadyCancelled(Exception):
    pass


class BookingInPast(Exception):
    pass


class BookingManager:
    _Lock = threading.RLock()   # shared lock: blocks two requests changing the file at once

    def __init__(self, FilePath="data/bookings.json", OnCancel=None, Now=datetime.now):
        self._FilePath = FilePath
        self._OnCancel = OnCancel   # Mission 4 (waitlist) connects here: called with the freed booking
        self._Now = Now

    # ---------- file ----------
    def _Load(self):
        if not os.path.exists(self._FilePath):
            return []
        with open(self._FilePath, encoding="utf-8") as f:
            return [Booking.FromDict(d) for d in json.load(f)]

    def _Save(self, Bookings):
        """Write to a temp file, then rename, so the file is never half-written."""
        folder = os.path.dirname(self._FilePath) or "."
        os.makedirs(folder, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump([b.ToDict() for b in Bookings], f, ensure_ascii=False, indent=2)
        os.replace(tmp, self._FilePath)

    def AddBooking(self, NewBooking):
        """Save a new booking (called after a room was reserved)."""
        with BookingManager._Lock:
            bookings = self._Load()
            bookings.append(NewBooking)
            self._Save(bookings)
        return NewBooking

    # ---------- Mission 3 ----------
    def GetUserBookings(self, UserId, IncludeCancelled=False):
        """The user's bookings, sorted by date and start time."""
        result = [b for b in self._Load()
                  if b.UserId == UserId and (IncludeCancelled or b.IsActive())]
        return sorted(result, key=lambda b: (b.Date, b.StartTime))

    def CancelBooking(self, UserId, BookingId):
        """
        Cancel a booking of this user.
        All checks run before saving, so a rejected request changes nothing.
        """
        with BookingManager._Lock:
            bookings = self._Load()
            booking = next((b for b in bookings if b.BookingId == BookingId), None)

            if booking is None:
                raise BookingNotFound(BookingId)
            if booking.UserId != UserId:
                raise NotYourBooking(BookingId)
            if not booking.IsActive():
                raise AlreadyCancelled(BookingId)
            if booking.StartDateTime() <= self._Now():
                raise BookingInPast(BookingId)

            booking.Status = CANCELLED
            self._Save(bookings)

        if self._OnCancel:
            self._OnCancel(booking)
        return booking
