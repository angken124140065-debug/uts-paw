import { useState, useRef } from 'react'

export default function RingkasanAI() {
  const [teks, setTeks] = useState('')
  const [hasil, setHasil] = useState('')
  const [memuat, setMemuat] = useState(false)
  const [galat, setGalat] = useState('')
  const controller = useRef(null)

  async function ringkas() {
    setMemuat(true)
    setGalat('')
    setHasil('')
    controller.current = new AbortController()

    try {
      const res = await fetch(
        'http://localhost:8002/ringkas-wisata',
        {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ teks }),
          signal: controller.current.signal
        }
      )

      if (res.status === 422) {
        throw new Error('Deskripsi harus berisi 50 sampai 4500 karakter.')
      }

      if (res.status === 502 || res.status === 503) {
        throw new Error('Layanan AI bermasalah. Silakan coba lagi.')
      }

      if (!res.ok) {
        throw new Error('Permintaan gagal.')
      }

      const data = await res.json()
      setHasil(data.poin.map(p => '- ' + p).join('\n'))
    } catch (err) {
      if (err.name === 'AbortError') {
        setGalat('Permintaan dibatalkan.')
      } else if (err instanceof TypeError) {
        setGalat('Server tidak dapat dihubungi.')
      } else {
        setGalat(err.message)
      }
    } finally {
      setMemuat(false)
      controller.current = null
    }
  }

  return (
    <section style={{maxWidth: 800, margin: '30px auto'}}>
      <h1>Ringkasan Deskripsi Wisata</h1>
      <p>Ringkas deskripsi destinasi wisata Lampung menggunakan AI.</p>

      <textarea
        rows={8}
        value={teks}
        maxLength={4500}
        onChange={e => setTeks(e.target.value)}
        placeholder="Masukkan deskripsi wisata..."
        style={{width: '100%', padding: 12}}
      />

      <p>{teks.length}/4500 karakter</p>

      <button onClick={ringkas} disabled={memuat}>
        {memuat ? 'Memuat...' : 'Ringkas dengan AI'}
      </button>

      {memuat && (
        <>
          <button onClick={() => controller.current?.abort()}>
            Batal
          </button>
          <p>AI sedang memproses. Perkiraan 5-60 detik, bisa lebih lama.</p>
        </>
      )}

      {galat && <p style={{color: 'red'}}>{galat}</p>}

      {hasil && (
        <section>
          <h2>Hasil Ringkasan</h2>
          <strong>Dibuat AI</strong>
          <p>Periksa kembali informasi wisata dan edit jika diperlukan.</p>
          <textarea
            rows={8}
            value={hasil}
            onChange={e => setHasil(e.target.value)}
            style={{width: '100%', padding: 12}}
          />
        </section>
      )}
    </section>
  )
}
