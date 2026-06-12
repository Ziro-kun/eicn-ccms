import { useEffect, useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

export default function SettingsAgencies() {
  const [agencies, setAgencies] = useState([])
  const [loading, setLoading] = useState(true)
  const [form, setForm] = useState({ agency_name: '', agency_type: '대리점', contact: '', phone: '' })
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api.get('/settings/agencies')
      .then((res) => setAgencies(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  const handleCreate = async () => {
    if (!form.agency_name.trim()) return
    setSaving(true)
    try {
      const res = await api.post('/settings/agencies', form)
      setAgencies((prev) => [...prev, res.data])
      setForm({ agency_name: '', agency_type: '대리점', contact: '', phone: '' })
    } catch (e) {
      alert(`등록 실패: ${e.message}`)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="page">
      <h1 className="page-title">대리점 관리</h1>

      <div className="card">
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr 1fr 1fr auto', gap: 10, marginBottom: 16 }}>
          <input placeholder="대리점명*" value={form.agency_name}
            onChange={(e) => setForm((f) => ({ ...f, agency_name: e.target.value }))} />
          <select value={form.agency_type} onChange={(e) => setForm((f) => ({ ...f, agency_type: e.target.value }))}>
            <option>대리점</option><option>LG</option><option>자체</option>
          </select>
          <input placeholder="담당자" value={form.contact}
            onChange={(e) => setForm((f) => ({ ...f, contact: e.target.value }))} />
          <input placeholder="연락처" value={form.phone}
            onChange={(e) => setForm((f) => ({ ...f, phone: e.target.value }))} />
          <button onClick={handleCreate} disabled={saving}>추가</button>
        </div>

        {loading ? <p>로딩 중...</p> : (
          <table className="table">
            <thead>
              <tr><th>대리점명</th><th>유형</th><th>담당자</th><th>연락처</th></tr>
            </thead>
            <tbody>
              {agencies.map((a) => (
                <tr key={a.agency_id}>
                  <td>{a.agency_name}</td>
                  <td>{a.agency_type}</td>
                  <td>{a.contact || '-'}</td>
                  <td>{a.phone || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
