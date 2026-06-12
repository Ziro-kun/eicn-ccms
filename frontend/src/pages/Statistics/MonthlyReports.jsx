import { useEffect, useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

export default function MonthlyReports() {
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)
  const [selected, setSelected] = useState(null)
  const [saving, setSaving] = useState(false)
  const [form, setForm] = useState({ memo_new: '', memo_add: '', memo_close: '', memo_educated: '' })

  useEffect(() => {
    api.get('/statistics/monthly-reports')
      .then((res) => setReports(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  const handleSelect = (r) => {
    setSelected(r)
    setForm({
      memo_new: r.memo_new || '',
      memo_add: r.memo_add || '',
      memo_close: r.memo_close || '',
      memo_educated: r.memo_educated || '',
    })
  }

  const handleSave = async () => {
    if (!selected) return
    setSaving(true)
    try {
      await api.post('/statistics/monthly-reports', {
        report_month: selected.report_month,
        product_line: selected.product_line,
        ...form,
      })
      alert('저장되었습니다.')
    } catch (e) {
      alert(`저장 실패: ${e.message}`)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="page">
      <h1 className="page-title">월별 보고 이력</h1>
      <div className="grid">
        <div className="card" style={{ maxHeight: 500, overflowY: 'auto' }}>
          <h3>이력 목록</h3>
          {loading ? <p>로딩 중...</p> : reports.length === 0 ? (
            <p style={{ color: '#888' }}>보고 이력이 없습니다.</p>
          ) : (
            <table className="table">
              <thead><tr><th>보고월</th><th>구분</th></tr></thead>
              <tbody>
                {reports.map((r) => (
                  <tr
                    key={r.report_id}
                    onClick={() => handleSelect(r)}
                    style={{ cursor: 'pointer', background: selected?.report_id === r.report_id ? '#eff6ff' : '' }}
                  >
                    <td>{r.report_month}</td>
                    <td>{r.product_line}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {selected && (
          <div className="card">
            <h3>{selected.report_month} / {selected.product_line}</h3>
            {['memo_new', 'memo_add', 'memo_close', 'memo_educated'].map((key) => (
              <div key={key} style={{ marginBottom: 12 }}>
                <label style={{ display: 'block', fontWeight: 500, marginBottom: 4 }}>
                  {{ memo_new: '신규', memo_add: '추가', memo_close: '해지', memo_educated: '상품설명완료' }[key]}
                </label>
                <textarea
                  value={form[key]}
                  onChange={(e) => setForm((f) => ({ ...f, [key]: e.target.value }))}
                  rows={3}
                  style={{ width: '100%', padding: 8, border: '1px solid #e0e0e0', borderRadius: 4, resize: 'vertical' }}
                />
              </div>
            ))}
            <button onClick={handleSave} disabled={saving}>
              {saving ? '저장 중...' : '저장'}
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
