from datetime import date, time
from uuid import uuid4

class ClassRoom:

    #_available_slots = {date : (start_time , end_time)}

    def __init__(self, available_slots : dict, room_capacity, room_number):
        self._available_slots = available_slots
        self._room_capacity = room_capacity
        self._room_number = room_number
        self._reservations = {}

    def reserve_room(self, requested_date : date, start_time : time, end_time : time, student_number) -> str | None:
        if not self._is_room_available(requested_date, start_time, end_time):
            return None

        if student_number <= 0 or self._room_capacity < student_number:
            return None

        if requested_date not in self._reservations:
            self._reservations[requested_date] = []

        confirmation_code = str(uuid4())

        self._reservations[requested_date].append((start_time, end_time, student_number, confirmation_code))

        return confirmation_code
        

    def _is_room_available(self, requested_date : date, start_time : time, end_time : time) -> bool:
        
        if requested_date not in self._available_slots:
            return False

        available_start, available_end = self._available_slots[requested_date]

        if not (available_start <= start_time < end_time <= available_end):
            return False

        for reserved_start, reserved_end, reserved_students, confirmation_code in self._reservations.get(requested_date, []):

            if start_time < reserved_end and end_time > reserved_start:
                return False

        return True

