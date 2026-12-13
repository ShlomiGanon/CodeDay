def test_find_available_rooms(bridge):
    #returns all available rooms with matching capacity
    #arrange

    bridge.reset_data()

    bridge.add_room(building=1, room_number=101, capacity=4)
    bridge.add_room(building=1, room_number=102, capacity=2)
    bridge.add_room(building=1, room_number=103, capacity=8)
    bridge.add_room(building=2, room_number=101, capacity=6)
    
    for building, room_number in [(1, 101), (1, 102),
                                  (1, 103), (2, 101)]:

        bridge.set_availability(
            building=building,
            room_number=room_number,
            date="2026-12-20",
            start="08:00",
            end="16:00"
        )

        bridge.login("234567899", "student2@example.com")

        bridge.reserve_room(
            building=1,
            room_number=103,
            date="2026-12-20",
            start_time="11:00",
            end_time="12:00",
            participants=5
    )

        bridge.login("123456782", "student@example.com")

        # Act
        result = bridge.find_available_rooms(
            date="2026-12-20",
            start_time="11:00",
            end_time="12:00",
            participants=3
    )

         # Assert
    assert len(result) == 2

    assert {
        "building": 1,
        "room_number": 101,
        "capacity": 4
        } in result

    assert {
             "building": 2,
             "room_number": 101,
             "capacity": 6
        } in result