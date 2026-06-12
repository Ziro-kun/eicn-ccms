import { useParams } from 'react-router-dom'
import '../../App.css'

export default function CustomerDetail() {
  const { id } = useParams()

  return (
    <div className="page">
      <h1 className="page-title">고객사 상세 (ID: {id})</h1>
      <div className="card">
        <p>고객사 상세 정보 - 구현 예정</p>
      </div>
    </div>
  )
}
