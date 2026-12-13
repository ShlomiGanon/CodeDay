// Small client for the Flask API in server.py.
const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(BASE + path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  let data = null
  try {
    data = await res.json()
  } catch {
    // no JSON body
  }
  if (!res.ok) {
    throw new Error(data?.error || `Request failed (${res.status})`)
  }
  return data
}

const qs = (params) => new URLSearchParams(params).toString()

export const api = {
  health: () => request('/'),

  getRooms: () => request('/rooms'),

  addRoom: ({ building, room_number, capacity }) =>
    request('/rooms', {
      method: 'POST',
      body: JSON.stringify({ building, room_number, capacity: Number(capacity) }),
    }),

  setAvailability: ({ building, room_number, date, start_time, end_time }) =>
    request('/rooms/availability', {
      method: 'POST',
      body: JSON.stringify({ building, room_number, date, start_time, end_time }),
    }),

  findAvailable: ({ date, start_time, end_time, participants }) =>
    request(`/rooms/available?${qs({ date, start_time, end_time, participants })}`),

  reserve: ({ building, room_number, date, start_time, end_time, participants, user_id }) =>
    request('/reservations', {
      method: 'POST',
      body: JSON.stringify({
        building,
        room_number,
        date,
        start_time,
        end_time,
        participants: Number(participants),
        user_id,
      }),
    }),

  getReservations: (user_id) => request(`/reservations?${qs({ user_id })}`),

  cancelReservation: (booking_id, user_id) =>
    request(`/reservations/${encodeURIComponent(booking_id)}?${qs({ user_id })}`, {
      method: 'DELETE',
    }),
}
