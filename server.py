from flask import Flask, jsonify, request
from datetime import date, time
from ClassRoom import ClassRoom
from Booking import Booking
from BookingManager import (
    BookingManager,
    BookingNotFound,
    NotYourBooking,
    AlreadyCancelled,
    BookingInPast
)

app = Flask(__name__)

rooms = {}


def _free_room_slot(booking):
    """When a booking is cancelled, remove it from the room so the slot opens up."""
    room = rooms.get((booking.Building, booking.RoomNumber))
    if room is None:
        return
    day = date.fromisoformat(booking.Date)
    room._reservations[day] = [
        r for r in room._reservations.get(day, []) if r[3] != booking.BookingId
    ]


booking_manager = BookingManager(OnCancel=_free_room_slot)


# Check server status
@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Server is running"}), 200


# Add a room
@app.route("/rooms", methods=["POST"])
def add_room():
    data = request.get_json()

    building = data["building"]
    room_number = data["room_number"]
    capacity = data["capacity"]

    room_id = (building, room_number)

    if room_id in rooms:
        return jsonify({"error": "Room already exists"}), 409

    if capacity <= 0:
        return jsonify({"error": "Invalid capacity"}), 400

    rooms[room_id] = ClassRoom({}, capacity, room_number)

    return jsonify({"message": "Room added"}), 201


# Get all rooms
@app.route("/rooms", methods=["GET"])
def get_rooms():
    result = []

    for (building, room_number), room in rooms.items():
        result.append({
            "building": building,
            "room_number": room_number,
            "capacity": room._room_capacity
        })

    return jsonify(result), 200


# Set room availability
@app.route("/rooms/availability", methods=["POST"])
def set_availability():
    data = request.get_json()

    room_id = (data["building"], data["room_number"])

    room = rooms.get(room_id)

    if room is None:
        return jsonify({"error": "Room not found"}), 404

    requested_date = date.fromisoformat(data["date"])
    start_time = time.fromisoformat(data["start_time"])
    end_time = time.fromisoformat(data["end_time"])

    if start_time >= end_time:
        return jsonify({"error": "Invalid time range"}), 400

    room._available_slots[requested_date] = (
        start_time, end_time
    )

    return jsonify({"message": "Availability updated"}), 200


# Find available rooms
@app.route("/rooms/available", methods=["GET"])
def available_rooms():

    requested_date = date.fromisoformat(
        request.args.get("date")
    )

    start_time = time.fromisoformat(
        request.args.get("start_time")
    )

    end_time = time.fromisoformat(
        request.args.get("end_time")
    )

    participants = request.args.get(
        "participants", type=int
    )

    if participants is None or participants <= 0:
        return jsonify({"error": "Invalid participants"}), 400

    result = []

    for (building, room_number), room in rooms.items():

        if room._room_capacity < participants:
            continue

        if room._is_room_available(
            requested_date, start_time, end_time
        ):
            result.append({
                "building": building,
                "room_number": room_number,
                "capacity": room._room_capacity
            })

    return jsonify(result), 200


# Reserve a room
@app.route("/reservations", methods=["POST"])
def reserve_room():
    data = request.get_json()

    room_id = (data["building"], data["room_number"])

    room = rooms.get(room_id)

    if room is None:
        return jsonify({"error": "Room not found"}), 404

    requested_date = date.fromisoformat(data["date"])
    start_time = time.fromisoformat(data["start_time"])
    end_time = time.fromisoformat(data["end_time"])
    participants = data["participants"]

    confirmation_code = room.reserve_room(
        requested_date,
        start_time,
        end_time,
        participants
    )

    if confirmation_code is None:
        return jsonify({"error": "Reservation failed"}), 409

    # Save the booking so the user can see / cancel it later
    user_id = data.get("user_id")
    if user_id:
        booking_manager.AddBooking(Booking(
            confirmation_code, str(user_id),
            data["building"], data["room_number"],
            requested_date.isoformat(),
            start_time.strftime("%H:%M"), end_time.strftime("%H:%M"),
            participants,
        ))

    return jsonify({
        "confirmation_code": confirmation_code
    }), 201


# Get user reservations
@app.route("/reservations", methods=["GET"])
def get_reservations():

    user_id = request.args.get("user_id")

    bookings = booking_manager.GetUserBookings(user_id)

    return jsonify([
        booking.ToDict() for booking in bookings
    ]), 200


# Cancel reservation
@app.route("/reservations/<booking_id>", methods=["DELETE"])
def cancel_reservation(booking_id):

    user_id = request.args.get("user_id")

    try:
        booking = booking_manager.CancelBooking(
            user_id, booking_id
        )

        return jsonify(booking.ToDict()), 200

    except BookingNotFound:
        return jsonify({"error": "Booking not found"}), 404

    except NotYourBooking:
        return jsonify({"error": "Permission denied"}), 403

    except AlreadyCancelled:
        return jsonify({"error": "Already cancelled"}), 409

    except BookingInPast:
        return jsonify({"error": "Booking is in the past"}), 409


# Handle invalid input
@app.errorhandler(ValueError)
@app.errorhandler(TypeError)
@app.errorhandler(KeyError)
def invalid_input(error):
    return jsonify({"error": "Invalid input"}), 400


if __name__ == "__main__":
    app.run(debug=True, port=5000)