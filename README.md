# CodeDay – Study Room Booking System

מערכת לשריון חדרי לימוד בקמפוס (קורס יסודות הנדסת תוכנה – יום קוד).

## Project Structure
* `User.py`, `Student.py`, `Admin.py` – מודלי משתמשים והרשאות (סטודנט ומנהל מערכת).
* `ClassRoom.py` – ייצוג חדר לימוד ובדיקת זמינות.
* `Booking.py`, `BookingManager.py` – ניהול הזמנות, צפייה בהזמנות וביטול הזמנות.
* `tests/` – בדיקות יחידה ובדיקות משימה (`pytest.ini`).
* `test_classroom.py`, `test_find_available_rooms.py`, `test_cancel_reservation.py` – קובצי בדיקה נוספים.

## User Stories Status
1. **Find available room** – `ClassRoom.py` / `test_find_available_rooms.py`
2. **Book a room** – בטיפול / שילוב
3. **View and cancel booking** – `Booking.py`, `BookingManager.py` (`tests/test_mission3.py`)
4. **Waitlist** – בהתאם למימוש בענף `feat/Mission4` (יש לעדכן בהגשה אם שולב סופית)
5. **Add room (Admin)** – בהתאם למימוש המנהל
6. **Set room availability (Admin)** – `Admin.py`

## Running Tests
ודאו ש־Python ו־`pytest` מותקנים, והריצו מתיקיית הפרויקט:

```bash
python -m pytest -q
