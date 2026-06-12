import { useEffect, useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

export default function CloseList() {
  const [tasks, setTasks] = useState([])
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({ product_line: '', ops_processed: '' })

  useEffect(() => {
    fetchData()
  }, [filters])

  const fetchData = () => {
    const params = {}
    if (filters.product_line) params.product_line = filters.product_line
    if (filters.ops_processed !== '') params.ops_processed = filters.ops_processed === 'true'

    api.get('/close/closed-customers', { params })
      .then((res) => setTasks(res.data.tasks || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  return (
    <div className="page">
      <h1 className="page-title">해지 고객 목록</h1>

      <div className="filter-section">
        <div className="filter-row">
          <div>
            <label>구분</label>
            <select value={filters.product_line} onChange={(e) => setFilters((f) => ({ ...f, product_line: e.target.value }))}>
              <option value="">전체</option>
              <option value="Lite">Lite</option>
              <option value="Pro">Pro</option>
            </select>
          </div>
          <div>
            <label>운영처리</label>
            <select value={filters.ops_processed} onChange={(e) => setFilters((f) => ({ ...f, ops_processed: e.target.value }))}>
              <option value="">전체</option>
              <option value="false">미완료</option>
              <option value="true">완료</option>
            </select>
          </div>
        </div>
      </div>

      <div className="card">
        <table className="table">
          <thead>
            <tr>
              <th>고객사명</th>
              <th>업종</th>
              <th>구분</th>
              <th>해지일</th>
              <th>회선수</th>
              <th>담당자</th>
              <th>운영처리</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan="7" style={{ textAlign: 'center' }}>로딩 중...</td></tr>
            ) : tasks.length === 0 ? (
              <tr><td colSpan="7" style={{ textAlign: 'center', color: '#888' }}>데이터가 없습니다.</td></tr>
            ) : tasks.map((t) => (
              <tr key={t.task_id}>
                <td>{t.company_name}</td>
                <td>{t.industry || '-'}</td>
                <td>{t.product_line}</td>
                <td>{t.close_date}</td>
                <td>{t.line_count}</td>
                <td>{t.sales_rep || '-'}</td>
                <td>
                  <span style={{
                    padding: '2px 8px',
                    borderRadius: 4,
                    fontSize: 12,
                    background: t.ops_processed ? '#dcfce7' : '#fee2e2',
                    color: t.ops_processed ? '#16a34a' : '#dc2626',
                  }}>
                    {t.ops_processed ? '완료' : '미완료'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
