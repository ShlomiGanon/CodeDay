def test_student_cannot_cancel_another_students_reservation(bridge):

    # Arrange
    bridge.reset_data()

    bridge.add_room(
        building=1,
        room_number=101,
        capacity=4
    )

    bridge.set_availability(
        building=1,
        room_number=101,
        date="2026-12-20",
        start="08:00",
        end="16:00"
    )

    bridge.login("123456782", "student@example.com")

    reservation_id = bridge.reserve_room(
        building=1,
        room_number=101,
        date="2026-12-20",
        start_time="11:00",
        end_time="12:00",
        participants=3
    )

    bridge.login("234567899", "student2@example.com")

    # Act
    result = bridge.cancel_reservation(reservation_id)

    # Assert
    assert result == False

    bridge.login("123456782", "student@example.com")

    reservations = bridge.get_my_reservations()

    assert any(
        reservation["id"] == reservation_id
        and reservation["status"] == "active"
        for reservation in reservations
    )

    available_rooms = bridge.find_available_rooms(
        date="2026-12-20",
        start_time="11:00",
        end_time="12:00",
        participants=3
    )

    assert available_rooms == []