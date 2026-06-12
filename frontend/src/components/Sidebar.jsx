import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import './Sidebar.css'

const MENU_TREE = [
  {
    id: 'M-01',
    label: '대시보드',
    path: '/',
  },
  {
    id: 'M-02',
    label: 'Task 처리',
    submenu: [
      { id: 'M-02-01', label: 'Task 목록', path: '/tasks' },
      { id: 'M-02-02', label: 'Task 신규 등록', path: '/tasks/create' },
    ],
  },
  {
    id: 'M-03',
    label: '고객사 관리',
    submenu: [
      { id: 'M-03-01', label: '고객사 목록', path: '/customers' },
      { id: 'M-03-03', label: '고객사 등록', path: '/customers/create' },
    ],
  },
  {
    id: 'M-04',
    label: '회선 관리',
    submenu: [
      { id: 'M-04-01', label: '회선 목록', path: '/lines' },
      { id: 'M-04-03', label: 'PBX세트 현황', path: '/lines/pbx-status' },
      { id: 'M-04-04', label: '내선번호 조회', path: '/lines/extension-search' },
    ],
  },
  {
    id: 'M-05',
    label: '해지 관리',
    submenu: [
      { id: 'M-05-01', label: '해지 고객 목록', path: '/close/closed' },
      { id: 'M-05-02', label: '개인정보 삭제 관리', path: '/close/deletion' },
    ],
  },
  {
    id: 'M-06',
    label: '통계',
    submenu: [
      { id: 'M-06-01', label: '요약 현황', path: '/statistics/summary' },
      { id: 'M-06-02', label: '월별 가입 현황', path: '/statistics/monthly' },
      { id: 'M-06-03', label: '상품별 비중', path: '/statistics/products' },
      { id: 'M-06-04', label: '업종별 현황', path: '/statistics/industry' },
      { id: 'M-06-05', label: '영업 유치 랭킹', path: '/statistics/ranking' },
      { id: 'M-06-07', label: '월별 보고 이력', path: '/statistics/reports' },
    ],
  },
  {
    id: 'M-07',
    label: '설정',
    submenu: [
      { id: 'M-07-01', label: '상품구분 관리', path: '/settings/categories' },
      { id: 'M-07-02', label: '해지사유 관리', path: '/settings/close-reasons' },
      { id: 'M-07-03', label: '부가상품 관리', path: '/settings/addons' },
      { id: 'M-07-04', label: '대리점 관리', path: '/settings/agencies' },
      { id: 'M-07-05', label: '담당자 관리', path: '/settings/contacts' },
      { id: 'M-07-06', label: 'PBX세트 관리', path: '/settings/pbx-sets' },
    ],
  },
]

export default function Sidebar() {
  const location = useLocation()
  const [expanded, setExpanded] = useState(() => {
    // 현재 경로에 해당하는 상위 메뉴를 기본 펼침
    const initial = {}
    MENU_TREE.forEach((item) => {
      if (item.submenu?.some((sub) => location.pathname.startsWith(sub.path))) {
        initial[item.id] = true
      }
    })
    return initial
  })

  const toggle = (id) =>
    setExpanded((prev) => ({ ...prev, [id]: !prev[id] }))

  const isActive = (path) =>
    path === '/' ? location.pathname === '/' : location.pathname.startsWith(path)

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <span className="sidebar-logo">Cloud Contact</span>
        <h1>관리 시스템</h1>
      </div>

      <nav className="sidebar-nav">
        {MENU_TREE.map((item) =>
          item.path ? (
            // 단일 메뉴 (대시보드)
            <Link
              key={item.id}
              to={item.path}
              className={`nav-link top-level ${isActive(item.path) ? 'active' : ''}`}
            >
              {item.label}
            </Link>
          ) : (
            // 서브메뉴 그룹
            <div key={item.id} className="nav-group">
              <button
                className={`nav-group-btn ${expanded[item.id] ? 'open' : ''}`}
                onClick={() => toggle(item.id)}
              >
                <span>{item.label}</span>
                <span className="chevron">{expanded[item.id] ? '▾' : '▸'}</span>
              </button>
              {expanded[item.id] && (
                <div className="submenu">
                  {item.submenu.map((sub) => (
                    <Link
                      key={sub.id}
                      to={sub.path}
                      className={`nav-link sub-link ${isActive(sub.path) ? 'active' : ''}`}
                    >
                      {sub.label}
                    </Link>
                  ))}
                </div>
              )}
            </div>
          )
        )}
      </nav>
    </aside>
  )
}
