import { useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

export default function ExtensionSearch() {
  const [input, setInput] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const search = async () => {
    if (!input.trim()) return
    setLoading(true)
    setError(null)
    try {
      const res = await api.get('/lines/extension-search', { params: { number: input } })
      setResult(res.data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') search()
  }

  return (
    <div className="page">
      <h1 className="page-title">내선번호 조회</h1>
      <p style={{ color: '#888', marginBottom: 16, fontSize: 14 }}>
        070 번호를 입력하세요 (하이픈 유무 무관, 070 생략 가능)
      </p>

      <div className="card">
        <div style={{ display: 'flex', gap: 12 }}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="예: 07051094001 또는 51094001"
            style={{ flex: 1, fontSize: 16, padding: '10px 14px' }}
          />
          <button onClick={search} disabled={loading} style={{ minWidth: 80 }}>
            {loading ? '조회 중...' : '조회'}
          </button>
        </div>

        {error && <p style={{ color: 'red', marginTop: 12 }}>{error}</p>}

        {result && (
          <div style={{ marginTop: 20 }}>
            {result.matched ? (
              <div style={{ background: '#f0f9ff', border: '1px solid #bae6fd', borderRadius: 8, padding: 20 }}>
                <div style={{ color: '#0369a1', fontWeight: 600, marginBottom: 12 }}>
                  매칭된 PBX세트 정보
                </div>
                <table className="table" style={{ background: 'transparent' }}>
                  <tbody>
                    {[
                      ['세트명', result.set_name],
                      ['구분', result.product_line],
                      ['트렁크번호', result.trunk_no],
                      ['PBX', result.pbx],
                      ['서버', result.server],
                      ['세트번호', result.set_no],
                      ['스펙', result.spec],
                      ['랙번호', result.rack_no],
                      ['매칭 번호 대역', result.matched_range],
                    ]
                      .filter(([, v]) => v)
                      .map(([label, value]) => (
                        <tr key={label}>
                          <td style={{ fontWeight: 500, color: '#555', width: 140 }}>{label}</td>
                          <td>{value}</td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div style={{ background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 8, padding: 20, color: '#991b1b' }}>
                <strong>해당 번호 대역 없음</strong>
                <p style={{ margin: '6px 0 0', fontSize: 14 }}>
                  입력: {result.input_number} → 정규화: {result.normalized}
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
