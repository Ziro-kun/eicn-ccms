import { useEffect, useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

export default function PBXStatus() {
  const [sets, setSets] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/lines/pbx-usage')
      .then((res) => setSets(res.data.pbx_sets || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="page"><p>로딩 중...</p></div>

  return (
    <div className="page">
      <h1 className="page-title">PBX세트 현황</h1>
      <div className="grid">
        {sets.map((p) => (
          <div
            key={p.pbx_set_id}
            className="card"
            style={{ borderLeft: `4px solid ${p.product_line === 'Lite' ? '#0066cc' : '#7c3aed'}` }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
              <div>
                <div style={{ fontWeight: 600, fontSize: 16 }}>{p.set_name}</div>
                <div style={{ fontSize: 12, color: '#888' }}>{p.product_line}</div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <div style={{ fontSize: 24, fontWeight: 700, color: p.usage_rate > 80 ? '#dc2626' : '#333' }}>
                  {p.usage_rate}%
                </div>
                <div style={{ fontSize: 12, color: '#888' }}>
                  {p.used_count} / {p.capacity}
                </div>
              </div>
            </div>
            <div style={{ height: 10, background: '#e5e7eb', borderRadius: 5, overflow: 'hidden' }}>
              <div
                style={{
                  height: '100%',
                  width: `${Math.min(p.usage_rate, 100)}%`,
                  background: p.usage_rate > 80 ? '#dc2626' : p.usage_rate > 60 ? '#ea580c' : '#16a34a',
                  borderRadius: 5,
                }}
              />
            </div>
            {p.trunk_no && (
              <div style={{ marginTop: 10, fontSize: 12, color: '#555' }}>
                트렁크: {p.trunk_no} {p.pbx && `| PBX: ${p.pbx}`}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
