import { useEffect, useState } from 'react'
import { KoleksiContext } from './koleksiContext.js'

const API = 'http://localhost:8002/item'

async function request(url, options) {
  const res = await fetch(url, options)
  if (!res.ok) {
    throw new Error(`Permintaan gagal (${res.status})`)
  }
  if (res.status === 204) return null
  return res.json()
}

export function KoleksiProvider({ children }) {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    request(API)
      .then(setItems)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  const tambah = async (item) => {
    const baru = await request(API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(item)
    })
    setItems(lama => [...lama, baru])
  }

  const ubah = async (id, item) => {
    const baru = await request(`${API}/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(item)
    })
    setItems(lama =>
      lama.map(i => i.id === id ? baru : i)
    )
  }

  const hapus = async (id) => {
    await request(`${API}/${id}`, {
      method: 'DELETE'
    })
    setItems(lama =>
      lama.filter(item => item.id !== id)
    )
  }

  return (
    <KoleksiContext.Provider
      value={{ items, loading, error, tambah, ubah, hapus }}>
      {children}
    </KoleksiContext.Provider>
  )
}
