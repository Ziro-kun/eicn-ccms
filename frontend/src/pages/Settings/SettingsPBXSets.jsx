import { useEffect, useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

export default function SettingsPBXSets() {
  const [sets, setSets] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/settings/pbx-sets')
      .then((res) => setSets(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="page">
      <h1 className="page-title">PBX세트 관리</h1>
      <p style={{ color: '#888', marginBottom: 16, fontSize: 14 }}>
        번호 대역 변경 시 내선번호 조회(M-04-04)에 즉시 반영됩니다.
      </p>

      {loading ? <p>로딩 중...</p> : sets.length === 0 ? (
        <div className="card"><p style={{ color: '#888' }}>등록된 PBX세트가 없습니다.</p></div>
      ) : (
        <div className="grid">
          {sets.map((p) => (
            <div key={p.pbx_set_id} className="card" style={{ borderLeft: `4px solid ${p.product_line === 'Lite' ? '#0066cc' : '#7c3aed'}` }}>
              <div style={{ fontWeight: 600, fontSize: 15, marginBottom: 8 }}>{p.set_name}</div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '4px 12px', fontSize: 13, color: '#555' }}>
                {[['구분', p.product_line], ['용량', p.capacity], ['트렁크', p.trunk_no], ['PBX', p.pbx], ['서버', p.server], ['랙번호', p.rack_no]].map(([label, val]) =>
                  val ? <div key={label}><span style={{ color: '#888' }}>{label}:</span> {val}</div> : null
                )}
              </div>
              <div style={{ marginTop: 10 }}>
                <div style={{ fontSize: 12, color: '#888', marginBottom: 4 }}>번호 대역</div>
                {(p.number_ranges || []).map((r, i) => (
                  <span key={i} style={{ display: 'inline-block', padding: '2px 8px', margin: '2px', background: '#f0f9ff', borderRadius: 4, fontSize: 12 }}>
                    {r.prefix}{r.start}~{r.prefix}{r.end}
                  </span>
                ))}
              </div>
              <div style={{ marginTop: 8, fontSize: 12, color: '#888' }}>
                사용: {p.used_count}/{p.capacity} ({p.usage_rate}%)
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
