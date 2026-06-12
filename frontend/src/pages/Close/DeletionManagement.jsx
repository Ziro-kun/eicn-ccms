import { useEffect, useState } from 'react'
import api from '../../utils/api'
import '../../App.css'

export default function DeletionManagement() {
  const [candidates, setCandidates] = useState([])
  const [loading, setLoading] = useState(true)
  const [processing, setProcessing] = useState(null)

  useEffect(() => {
    fetchCandidates()
  }, [])

  const fetchCandidates = () => {
    api.get('/close/deletion-candidates')
      .then((res) => setCandidates(res.data.candidates || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  const handleMarkDeleted = async (customerId, companyName) => {
    if (!confirm(`"${companyName}"의 개인정보 삭제 완료 처리하시겠습니까?`)) return
    setProcessing(customerId)
    try {
      await api.patch(`/close/${customerId}/mark-deleted`)
      setCandidates((prev) => prev.filter((c) => c.customer_id !== customerId))
      alert('삭제 완료 처리되었습니다.')
    } catch (e) {
      alert(`처리 실패: ${e.message}`)
    } finally {
      setProcessing(null)
    }
  }

  return (
    <div className="page">
      <h1 className="page-title">개인정보 삭제 관리</h1>
      <p style={{ color: '#888', marginBottom: 16, fontSize: 14 }}>
        전체해지 후 1개월 경과 고객사 자동 표시 (삭제 완료 처리 필요)
      </p>

      <div className="card">
        {loading ? (
          <p>로딩 중...</p>
        ) : candidates.length === 0 ? (
          <p style={{ color: '#16a34a', padding: 12 }}>삭제 처리 대상이 없습니다.</p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>고객사명</th>
                <th>최종 해지일</th>
                <th>경과일수</th>
                <th>처리</th>
              </tr>
            </thead>
            <tbody>
              {candidates.map((c) => (
                <tr key={c.customer_id} style={{ background: '#fef2f2' }}>
                  <td>{c.company_name}</td>
                  <td>{c.last_close_date || '-'}</td>
                  <td>
                    <span style={{ color: '#dc2626', fontWeight: 600 }}>
                      {c.days_elapsed !== null ? `${c.days_elapsed}일` : '-'}
                    </span>
                  </td>
                  <td>
                    <button
                      onClick={() => handleMarkDeleted(c.customer_id, c.company_name)}
                      disabled={processing === c.customer_id}
                      style={{ background: '#dc2626', fontSize: 12, padding: '4px 12px' }}
                    >
                      {processing === c.customer_id ? '처리 중...' : '삭제 완료'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
