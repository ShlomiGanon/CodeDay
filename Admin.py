from datetime import datetime
from User import User


class Admin(User):
    def __init__(self, Email, Password):
        super().__init__(Email, Password)

    # User story 6: set the date and hours a room can be booked
    def set_availability(self, room, day, start_time, end_time):
        """day: "YYYY-MM-DD", start_time / end_time: "HH:MM".
        Returns True on success, raises ValueError on bad input
        (nothing is changed when the input is rejected)."""
        check_day(day)
        start = check_time(start_time)
        end = check_time(end_time)
        if start >= end:
            raise ValueError("start time must be before end time")
        room._AvilableSlots[day] = (start_time, end_time)
        return True

    def remove_availability(self, room, day):
        if day not in room._AvilableSlots:
            raise ValueError("room has no availability on " + day)
        del room._AvilableSlots[day]
        return True

    def get_availability(self, room):
        return dict(room._AvilableSlots)


def check_day(day):
    try:
        d = datetime.strptime(day, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        raise ValueError("day must be in format YYYY-MM-DD")
    if d < datetime.now().date():
        raise ValueError("day cannot be in the past")
    return d


def check_time(time_text):
    try:
        return datetime.strptime(time_text, "%H:%M").time()
    except (ValueError, TypeError):
        raise ValueError("time must be in format HH:MM")


# API entry point: only an Admin is allowed to change availability
def api_set_availability(user, room, day, start_time, end_time):
    if not isinstance(user, Admin):
        raise PermissionError("only an admin can set room availability")
    return user.set_availability(room, day, start_time, end_time)


def api_remove_availability(user, room, day):
    if not isinstance(user, Admin):
        raise PermissionError("only an admin can remove room availability")
    return user.remove_availability(room, day)
