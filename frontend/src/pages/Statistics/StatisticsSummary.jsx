import { useEffect, useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

export default function StatisticsSummary() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [productLine, setProductLine] = useState('')

  useEffect(() => {
    const params = {}
    if (productLine) params.product_line = productLine
    api.get('/statistics/summary', { params })
      .then((res) => setData(res.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [productLine])

  return (
    <div className="page">
      <h1 className="page-title">요약 현황 (Summary)</h1>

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
        <>
          <div className="card">
            <h3>상품별 유치 현황</h3>
            <table className="table">
              <thead>
                <tr><th>상품구분</th><th>고객수</th><th>회선수</th></tr>
              </thead>
              <tbody>
                {data?.by_product?.length === 0 ? (
                  <tr><td colSpan="3" style={{ textAlign: 'center', color: '#888' }}>데이터 없음</td></tr>
                ) : data?.by_product?.map((r, i) => (
                  <tr key={i}>
                    <td>{r.category_name}</td>
                    <td>{r.customer_count}</td>
                    <td>{r.line_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <h3>약정별 비중</h3>
            <table className="table">
              <thead>
                <tr><th>약정기간</th><th>고객수</th><th>회선수</th></tr>
              </thead>
              <tbody>
                {data?.by_contract?.map((r, i) => (
                  <tr key={i}>
                    <td>{r.contract_period || '미지정'}</td>
                    <td>{r.customer_count}</td>
                    <td>{r.line_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  )
}
