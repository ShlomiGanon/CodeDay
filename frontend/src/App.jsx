import { useEffect, useState } from 'react'
import { api } from './api'
import './App.css'

const today = () => new Date().toISOString().slice(0, 10)

function Message({ msg }) {
  if (!msg) return null
  return <p className={`msg ${msg.type}`}>{msg.text}</p>
}

// Runs an API call and turns the result into a success / error message.
function useAction() {
  const [msg, setMsg] = useState(null)
  const [busy, setBusy] = useState(false)
  const run = async (fn, successText) => {
    setBusy(true)
    setMsg(null)
    try {
      const result = await fn()
      if (successText) {
        setMsg({ type: 'ok', text: typeof successText === 'function' ? successText(result) : successText })
      }
      return result
    } catch (e) {
      setMsg({ type: 'err', text: e.message })
      return undefined
    } finally {
      setBusy(false)
    }
  }
  return { msg, setMsg, busy, run }
}

/* ---------------- Rooms (admin) ---------------- */

function RoomsTab() {
  const [rooms, setRooms] = useState([])
  const list = useAction()
  const add = useAction()
  const avail = useAction()

  const [newRoom, setNewRoom] = useState({ building: '', room_number: '', capacity: 20 })
  const [slot, setSlot] = useState({
    room: '', date: today(), start_time: '08:00', end_time: '18:00',
  })

  const load = () => list.run(api.getRooms).then((r) => r && setRooms(r))
  useEffect(() => { load() }, [])

  const onAdd = async (e) => {
    e.preventDefault()
    const ok = await add.run(() => api.addRoom(newRoom), 'Room added')
    if (ok) {
      setNewRoom({ building: '', room_number: '', capacity: 20 })
      load()
    }
  }

  const onAvail = (e) => {
    e.preventDefault()
    const [building, room_number] = JSON.parse(slot.room || '[]')
    avail.run(
      () => api.setAvailability({ building, room_number, ...slot }),
      'Availability updated',
    )
  }

  return (
    <div className="grid">
      <section className="card">
        <h2>Add room</h2>
        <form onSubmit={onAdd}>
          <label>Building
            <input required value={newRoom.building}
              onChange={(e) => setNewRoom({ ...newRoom, building: e.target.value })} />
          </label>
          <label>Room number
            <input required value={newRoom.room_number}
              onChange={(e) => setNewRoom({ ...newRoom, room_number: e.target.value })} />
          </label>
          <label>Capacity
            <input type="number" min="1" required value={newRoom.capacity}
              onChange={(e) => setNewRoom({ ...newRoom, capacity: e.target.value })} />
          </label>
          <button disabled={add.busy}>Add room</button>
        </form>
        <Message msg={add.msg} />
      </section>

      <section className="card">
        <h2>Set availability</h2>
        <form onSubmit={onAvail}>
          <label>Room
            <select required value={slot.room}
              onChange={(e) => setSlot({ ...slot, room: e.target.value })}>
              <option value="">Choose a room…</option>
              {rooms.map((r) => (
                <option key={r.building + r.room_number}
                  value={JSON.stringify([r.building, r.room_number])}>
                  {r.building} / {r.room_number}
                </option>
              ))}
            </select>
          </label>
          <label>Date
            <input type="date" required value={slot.date}
              onChange={(e) => setSlot({ ...slot, date: e.target.value })} />
          </label>
          <div className="row">
            <label>From
              <input type="time" required value={slot.start_time}
                onChange={(e) => setSlot({ ...slot, start_time: e.target.value })} />
            </label>
            <label>To
              <input type="time" required value={slot.end_time}
                onChange={(e) => setSlot({ ...slot, end_time: e.target.value })} />
            </label>
          </div>
          <button disabled={avail.busy}>Save availability</button>
        </form>
        <Message msg={avail.msg} />
      </section>

      <section className="card wide">
        <div className="head">
          <h2>All rooms</h2>
          <button className="ghost" onClick={load}>Refresh</button>
        </div>
        <Message msg={list.msg} />
        {rooms.length === 0 ? (
          <p className="empty">No rooms yet.</p>
        ) : (
          <table>
            <thead><tr><th>Building</th><th>Room</th><th>Capacity</th></tr></thead>
            <tbody>
              {rooms.map((r) => (
                <tr key={r.building + r.room_number}>
                  <td>{r.building}</td><td>{r.room_number}</td><td>{r.capacity}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  )
}

/* ---------------- Find & book ---------------- */

function BookTab({ userId }) {
  const [query, setQuery] = useState({
    date: today(), start_time: '10:00', end_time: '11:00', participants: 1,
  })
  const [results, setResults] = useState(null)
  const search = useAction()
  const book = useAction()

  const onSearch = async (e) => {
    e?.preventDefault()
    book.setMsg(null)
    const r = await search.run(() => api.findAvailable(query))
    if (r) setResults(r)
  }

  const onBook = async (room) => {
    if (!userId) {
      book.setMsg({ type: 'err', text: 'Enter your user ID at the top first.' })
      return
    }
    const r = await book.run(
      () => api.reserve({ ...query, building: room.building, room_number: room.room_number, user_id: userId }),
      (res) => `Booked ${room.building} / ${room.room_number}. Confirmation: ${res.confirmation_code}`,
    )
    if (r) onSearch()
  }

  return (
    <div className="grid">
      <section className="card">
        <h2>Find a room</h2>
        <form onSubmit={onSearch}>
          <label>Date
            <input type="date" required value={query.date}
              onChange={(e) => setQuery({ ...query, date: e.target.value })} />
          </label>
          <div className="row">
            <label>From
              <input type="time" required value={query.start_time}
                onChange={(e) => setQuery({ ...query, start_time: e.target.value })} />
            </label>
            <label>To
              <input type="time" required value={query.end_time}
                onChange={(e) => setQuery({ ...query, end_time: e.target.value })} />
            </label>
          </div>
          <label>Participants
            <input type="number" min="1" required value={query.participants}
              onChange={(e) => setQuery({ ...query, participants: e.target.value })} />
          </label>
          <button disabled={search.busy}>Search</button>
        </form>
        <Message msg={search.msg} />
      </section>

      <section className="card">
        <h2>Available rooms</h2>
        <Message msg={book.msg} />
        {results === null ? (
          <p className="empty">Search to see available rooms.</p>
        ) : results.length === 0 ? (
          <p className="empty">No rooms available for that time.</p>
        ) : (
          <ul className="list">
            {results.map((r) => (
              <li key={r.building + r.room_number}>
                <div>
                  <strong>{r.building} / {r.room_number}</strong>
                  <span className="sub">Capacity {r.capacity}</span>
                </div>
                <button disabled={book.busy} onClick={() => onBook(r)}>Book</button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}

/* ---------------- My reservations ---------------- */

function ReservationsTab({ userId }) {
  const [items, setItems] = useState([])
  const list = useAction()
  const cancel = useAction()

  const load = () => {
    if (!userId) return
    list.run(() => api.getReservations(userId)).then((r) => r && setItems(r))
  }
  useEffect(() => { load() }, [userId])

  const onCancel = async (b) => {
    if (!confirm(`Cancel booking for ${b.building} / ${b.room} on ${b.date}?`)) return
    const r = await cancel.run(() => api.cancelReservation(b.id, userId), 'Booking cancelled')
    if (r) load()
  }

  if (!userId) {
    return <section className="card"><p className="empty">Enter your user ID at the top to see your reservations.</p></section>
  }

  return (
    <section className="card">
      <div className="head">
        <h2>My reservations</h2>
        <button className="ghost" onClick={load}>Refresh</button>
      </div>
      <Message msg={list.msg} />
      <Message msg={cancel.msg} />
      {items.length === 0 ? (
        <p className="empty">No active reservations.</p>
      ) : (
        <table>
          <thead>
            <tr><th>Room</th><th>Date</th><th>Time</th><th>People</th><th></th></tr>
          </thead>
          <tbody>
            {items.map((b) => (
              <tr key={b.id}>
                <td>{b.building} / {b.room}</td>
                <td>{b.date}</td>
                <td>{b.start}–{b.end}</td>
                <td>{b.participants}</td>
                <td><button className="danger" disabled={cancel.busy} onClick={() => onCancel(b)}>Cancel</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  )
}

/* ---------------- App ---------------- */

const TABS = [
  { id: 'book', label: 'Find & book' },
  { id: 'mine', label: 'My reservations' },
  { id: 'rooms', label: 'Manage rooms' },
]

export default function App() {
  const [tab, setTab] = useState('book')
  const [userId, setUserId] = useState(() => localStorage.getItem('userId') || '')
  const [online, setOnline] = useState(null)

  useEffect(() => { localStorage.setItem('userId', userId) }, [userId])
  useEffect(() => {
    api.health().then(() => setOnline(true)).catch(() => setOnline(false))
  }, [])

  return (
    <div className="app">
      <header>
        <h1>Room Booking</h1>
        <span className={`status ${online ? 'on' : online === false ? 'off' : ''}`}>
          {online === null ? 'Connecting…' : online ? 'Server online' : 'Server offline'}
        </span>
        <label className="user">User ID
          <input value={userId} placeholder="e.g. 123456789"
            onChange={(e) => setUserId(e.target.value.trim())} />
        </label>
      </header>

      <nav>
        {TABS.map((t) => (
          <button key={t.id} className={tab === t.id ? 'active' : ''} onClick={() => setTab(t.id)}>
            {t.label}
          </button>
        ))}
      </nav>

      <main>
        {tab === 'book' && <BookTab userId={userId} />}
        {tab === 'mine' && <ReservationsTab userId={userId} />}
        {tab === 'rooms' && <RoomsTab />}
      </main>
    </div>
  )
}
