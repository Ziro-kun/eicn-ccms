import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../utils/api'
import '../App.css'

function SummaryCard({ title, value, sub, color }) {
  return (
    <div className="card" style={{ borderTop: `4px solid ${color || '#0066cc'}` }}>
      <div style={{ fontSize: 13, color: '#888', marginBottom: 6 }}>{title}</div>
      <div style={{ fontSize: 32, fontWeight: 700, color: color || '#0066cc' }}>{value ?? '-'}</div>
      {sub && <div style={{ fontSize: 12, color: '#aaa', marginTop: 4 }}>{sub}</div>}
    </div>
  )
}

export default function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [incompleteTasks, setIncompleteTasks] = useState([])
  const [pbxUsage, setPbxUsage] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    Promise.all([
      api.get('/dashboard/summary'),
      api.get('/dashboard/incomplete-tasks'),
      api.get('/dashboard/pbx-usage'),
    ])
      .then(([s, t, p]) => {
        setSummary(s.data)
        setIncompleteTasks(t.data.tasks || [])
        setPbxUsage(p.data.pbx_sets || [])
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="page"><p>로딩 중...</p></div>
  if (error) return <div className="page"><p style={{ color: 'red' }}>오류: {error}</p></div>

  return (
    <div className="page">
      <h1 className="page-title">대시보드</h1>

      <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))' }}>
        <SummaryCard title="운영중 고객사" value={summary?.active_customers} color="#0066cc" />
        <SummaryCard
          title="실사용회선 (전체)"
          value={summary?.total_active_lines}
          sub={`Lite ${summary?.lite_customers ?? 0}사 / Pro ${summary?.pro_customers ?? 0}사`}
          color="#7c3aed"
        />
        <SummaryCard title="이번달 개통" value={summary?.monthly_setup} color="#16a34a" />
        <SummaryCard title="이번달 추가" value={summary?.monthly_add} color="#0891b2" />
        <SummaryCard title="이번달 해지" value={summary?.monthly_close} color="#dc2626" />
        <SummaryCard
          title="미완료 Task"
          value={summary?.incomplete_tasks}
          color={summary?.incomplete_tasks > 0 ? '#ea580c' : '#16a34a'}
        />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginTop: 0 }}>
        {/* 미완료 Task 목록 */}
        <div className="card">
          <h3 style={{ marginBottom: 12 }}>미완료 Task</h3>
          {incompleteTasks.length === 0 ? (
            <p style={{ color: '#888', fontSize: 14 }}>모든 task가 처리되었습니다.</p>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>고객사</th>
                  <th>유형</th>
                  <th>날짜</th>
                  <th>담당자</th>
                </tr>
              </thead>
              <tbody>
                {incompleteTasks.slice(0, 10).map((t) => (
                  <tr key={t.task_id} style={{ cursor: 'pointer' }}>
                    <td>
                      <Link to={`/customers/${t.customer_id}`} style={{ color: '#0066cc' }}>
                        {t.company_name}
                      </Link>
                    </td>
                    <td>
                      <span
                        style={{
                          padding: '2px 8px',
                          borderRadius: 4,
                          fontSize: 12,
                          background:
                            t.task_type === '해지' ? '#fee2e2' : t.task_type === '개통' ? '#dcfce7' : '#dbeafe',
                          color:
                            t.task_type === '해지' ? '#dc2626' : t.task_type === '개통' ? '#16a34a' : '#0066cc',
                        }}
                      >
                        {t.task_type}
                      </span>
                    </td>
                    <td>{t.task_date}</td>
                    <td>{t.sales_rep || '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* PBX세트 사용률 */}
        <div className="card">
          <h3 style={{ marginBottom: 12 }}>PBX세트 사용률</h3>
          {pbxUsage.length === 0 ? (
            <p style={{ color: '#888', fontSize: 14 }}>PBX세트 데이터가 없습니다.</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {pbxUsage.map((p) => (
                <div key={p.pbx_set_id}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13, marginBottom: 4 }}>
                    <span>{p.set_name}</span>
                    <span style={{ color: '#888' }}>
                      {p.used_count}/{p.capacity} ({p.usage_rate}%)
                    </span>
                  </div>
                  <div style={{ height: 8, background: '#e5e7eb', borderRadius: 4, overflow: 'hidden' }}>
                    <div
                      style={{
                        height: '100%',
                        width: `${Math.min(p.usage_rate, 100)}%`,
                        background: p.usage_rate > 80 ? '#dc2626' : p.usage_rate > 60 ? '#ea580c' : '#16a34a',
                        borderRadius: 4,
                        transition: 'width 0.3s',
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
