from datetime import datetime

ACTIVE = "active"
CANCELLED = "cancelled"


class Booking:
    """
    One room booking.
    Room id = building + room number (same room number in two buildings = two rooms).
    Times are "HH:MM", date is "YYYY-MM-DD".
    """

    def __init__(self, BookingId, UserId, Building, RoomNumber, Date, StartTime, EndTime,
                 Participants, Status=ACTIVE):
        self.BookingId = BookingId
        self.UserId = UserId            # national ID (תעודת זהות) of the student
        self.Building = Building
        self.RoomNumber = RoomNumber
        self.Date = Date
        self.StartTime = StartTime
        self.EndTime = EndTime
        self.Participants = Participants
        self.Status = Status

    def RoomId(self):
        return (self.Building, self.RoomNumber)

    def IsActive(self):
        return self.Status == ACTIVE

    def StartDateTime(self):
        return datetime.strptime(f"{self.Date} {self.StartTime}", "%Y-%m-%d %H:%M")

    def OverlapsWith(self, other):
        """Same room, same date, and the time ranges overlap. 10-12 and 12-13 do NOT overlap."""
        return (self.RoomId() == other.RoomId() and self.Date == other.Date
                and self.StartTime < other.EndTime and other.StartTime < self.EndTime)

    def ToDict(self):
        return {
            "id": self.BookingId, "user_id": self.UserId,
            "building": self.Building, "room": self.RoomNumber,
            "date": self.Date, "start": self.StartTime, "end": self.EndTime,
            "participants": self.Participants, "status": self.Status,
        }

    @staticmethod
    def FromDict(d):
        return Booking(d["id"], d["user_id"], d["building"], d["room"], d["date"],
                       d["start"], d["end"], d["participants"], d.get("status", ACTIVE))
