import { useEffect, useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

export default function MonthlyTrends() {
  const [data, setData] = useState(null)
  const [year, setYear] = useState(new Date().getFullYear())
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/statistics/monthly-trends', { params: { year } })
      .then((res) => setData(res.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [year])

  return (
    <div className="page">
      <h1 className="page-title">월별 가입 현황</h1>

      <div className="filter-section">
        <div className="filter-row">
          <label>연도</label>
          <select value={year} onChange={(e) => setYear(Number(e.target.value))}>
            {[2024, 2025, 2026].map((y) => <option key={y} value={y}>{y}년</option>)}
          </select>
        </div>
      </div>

      {loading ? <p>로딩 중...</p> : (
        <div className="card">
          <table className="table">
            <thead>
              <tr><th>월</th><th>유형</th><th>고객수</th><th>회선수</th></tr>
            </thead>
            <tbody>
              {data?.trends?.length === 0 ? (
                <tr><td colSpan="4" style={{ textAlign: 'center', color: '#888' }}>데이터 없음</td></tr>
              ) : data?.trends?.map((r, i) => (
                <tr key={i}>
                  <td>{r.month}월</td>
                  <td>{r.task_type}</td>
                  <td>{r.customer_count}</td>
                  <td>{r.line_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
