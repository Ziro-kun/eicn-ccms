import { useEffect, useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

export default function SalesRanking() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [productLine, setProductLine] = useState('')

  useEffect(() => {
    const params = {}
    if (productLine) params.product_line = productLine
    api.get('/statistics/sales-ranking', { params })
      .then((res) => setData(res.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [productLine])

  return (
    <div className="page">
      <h1 className="page-title">영업 유치 랭킹</h1>

      <div className="filter-section">
        <div className="filter-row">
          <label>구분</label>
          <select value={productLine} onChange={(e) => setProductLine(e.target.value)}>
            <option value="">전체</option>
            <option value="Lite">Lite</option>
            <option value="Pro">Pro</option>
          </select>
        </div>
      </div>

      {loading ? <p>로딩 중...</p> : (
        <div className="grid">
          <div className="card">
            <h3 style={{ marginBottom: 12 }}>대리점별 랭킹</h3>
            <table className="table">
              <thead>
                <tr><th>순위</th><th>대리점</th><th>회선수</th><th>비율</th></tr>
              </thead>
              <tbody>
                {data?.agency_ranking?.length === 0 ? (
                  <tr><td colSpan="4" style={{ textAlign: 'center', color: '#888' }}>데이터 없음</td></tr>
                ) : data?.agency_ranking?.map((r) => (
                  <tr key={r.rank}>
                    <td style={{ fontWeight: 600 }}>{r.rank}</td>
                    <td>{r.agency_name}</td>
                    <td>{r.total_lines}</td>
                    <td>{r.ratio}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <h3 style={{ marginBottom: 12 }}>영업사원별 랭킹</h3>
            <table className="table">
              <thead>
                <tr><th>순위</th><th>이름</th><th>회선수</th><th>비율</th></tr>
              </thead>
              <tbody>
                {data?.sales_ranking?.length === 0 ? (
                  <tr><td colSpan="4" style={{ textAlign: 'center', color: '#888' }}>데이터 없음</td></tr>
                ) : data?.sales_ranking?.map((r) => (
                  <tr key={r.rank}>
                    <td style={{ fontWeight: 600 }}>{r.rank}</td>
                    <td>{r.name}</td>
                    <td>{r.total_lines}</td>
                    <td>{r.ratio}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
