import { useEffect, useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

const ROLES = ['EICN영업', 'LG영업', '고객사담당']

export default function SettingsContacts() {
  const [contacts, setContacts] = useState([])
  const [loading, setLoading] = useState(true)
  const [roleFilter, setRoleFilter] = useState('')
  const [form, setForm] = useState({ name: '', role: 'EICN영업', phone: '', email: '', org_name: '' })
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api.get('/settings/contacts', { params: roleFilter ? { role: roleFilter } : {} })
      .then((res) => setContacts(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [roleFilter])

  const handleCreate = async () => {
    if (!form.name.trim()) return
    setSaving(true)
    try {
      const res = await api.post('/settings/contacts', form)
      setContacts((prev) => [...prev, res.data])
      setForm({ name: '', role: 'EICN영업', phone: '', email: '', org_name: '' })
    } catch (e) {
      alert(`등록 실패: ${e.message}`)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="page">
      <h1 className="page-title">담당자 관리</h1>

      <div className="filter-section">
        <div className="filter-row">
          <label>role 필터</label>
          <select value={roleFilter} onChange={(e) => setRoleFilter(e.target.value)}>
            <option value="">전체</option>
            {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
        </div>
      </div>

      <div className="card">
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr 1fr 1fr 1fr auto', gap: 8, marginBottom: 16 }}>
          <input placeholder="이름*" value={form.name} onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))} />
          <select value={form.role} onChange={(e) => setForm((f) => ({ ...f, role: e.target.value }))}>
            {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
          <input placeholder="연락처" value={form.phone} onChange={(e) => setForm((f) => ({ ...f, phone: e.target.value }))} />
          <input placeholder="이메일" value={form.email} onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))} />
          <input placeholder="소속" value={form.org_name} onChange={(e) => setForm((f) => ({ ...f, org_name: e.target.value }))} />
          <button onClick={handleCreate} disabled={saving}>추가</button>
        </div>

        {loading ? <p>로딩 중...</p> : (
          <table className="table">
            <thead>
              <tr><th>이름</th><th>Role</th><th>연락처</th><th>이메일</th><th>소속</th></tr>
            </thead>
            <tbody>
              {contacts.map((c) => (
                <tr key={c.contact_id}>
                  <td>{c.name}</td>
                  <td><span style={{ padding: '2px 8px', background: '#eff6ff', color: '#0066cc', borderRadius: 4, fontSize: 12 }}>{c.role}</span></td>
                  <td>{c.phone || '-'}</td>
                  <td>{c.email || '-'}</td>
                  <td>{c.org_name || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
