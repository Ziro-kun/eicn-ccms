import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import axios from 'axios'
import '../../App.css'

export default function TaskList() {
  const [tasks, setTasks] = useState([])
  const [filters, setFilters] = useState({
    task_type: '',
    ops_processed: '',
    sales_rep: ''
  })

  useEffect(() => {
    fetchTasks()
  }, [filters])

  const fetchTasks = async () => {
    try {
      const response = await axios.get('/api/tasks/', { params: filters })
      setTasks(response.data.tasks || [])
    } catch (error) {
      console.error('Failed to fetch tasks:', error)
    }
  }

  const handleFilterChange = (e) => {
    const { name, value } = e.target
    setFilters(prev => ({
      ...prev,
      [name]: value || undefined
    }))
  }

  return (
    <div className="page">
      <h1 className="page-title">Task 목록</h1>

      <div className="button-group">
        <Link to="/tasks/create">
          <button>신규 Task 등록</button>
        </Link>
      </div>

      <div className="filter-section">
        <div className="filter-row">
          <div>
            <label>Task 유형</label>
            <select name="task_type" value={filters.task_type} onChange={handleFilterChange}>
              <option value="">전체</option>
              <option value="개통">개통</option>
              <option value="추가">추가</option>
              <option value="해지">해지</option>
            </select>
          </div>

          <div>
            <label>운영처리 완료</label>
            <select name="ops_processed" value={filters.ops_processed} onChange={handleFilterChange}>
              <option value="">전체</option>
              <option value="false">미완료</option>
              <option value="true">완료</option>
            </select>
          </div>

          <div>
            <label>담당자</label>
            <input
              type="text"
              name="sales_rep"
              value={filters.sales_rep}
              onChange={handleFilterChange}
              placeholder="담당자명"
            />
          </div>
        </div>
      </div>

      <div className="card">
        <table className="table">
          <thead>
            <tr>
              <th>고객사명</th>
              <th>Task 유형</th>
              <th>상품구분</th>
              <th>회선수</th>
              <th>담당영업</th>
              <th>Task 날짜</th>
              <th>운영처리</th>
            </tr>
          </thead>
          <tbody>
            {tasks.length === 0 ? (
              <tr>
                <td colSpan="7" style={{ textAlign: 'center', padding: '20px' }}>
                  데이터가 없습니다.
                </td>
              </tr>
            ) : (
              tasks.map(task => (
                <tr key={task.task_id}>
                  <td>{task.customer?.company_name || '-'}</td>
                  <td>{task.task_type}</td>
                  <td>{task.product_line}</td>
                  <td>{task.line_count}</td>
                  <td>{task.sales_rep}</td>
                  <td>{new Date(task.task_date).toLocaleDateString('ko-KR')}</td>
                  <td>{task.ops_processed ? '완료' : '미완료'}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
