import { useEffect, useState } from 'react'
import { useLocation } from 'react-router-dom'
import api from '../../utils/api'
import '../../App.css'

const PAGE_CONFIG = {
  '/settings/categories': {
    title: '상품구분 관리',
    endpoint: '/settings/product-categories',
    nameKey: 'category_name',
    nameLabel: '상품구분명',
    idKey: 'product_category_id',
    extra: (item) => item.product_line,
  },
  '/settings/close-reasons': {
    title: '해지사유 관리',
    endpoint: '/settings/close-reasons',
    nameKey: 'reason_name',
    nameLabel: '해지사유명',
    idKey: 'close_reason_id',
    extra: (item) => item.product_line || '공통',
  },
  '/settings/addons': {
    title: '부가상품 관리',
    endpoint: '/settings/addons',
    nameKey: 'addon_name',
    nameLabel: '부가상품명',
    idKey: 'addon_id',
    extra: (item) => item.product_line || '공통',
  },
}

export default function SettingsCategories() {
  const location = useLocation()
  const config = PAGE_CONFIG[location.pathname] || PAGE_CONFIG['/settings/categories']
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [newName, setNewName] = useState('')
  const [newProductLine, setNewProductLine] = useState('Lite')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api.get(config.endpoint)
      .then((res) => setItems(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [config.endpoint])

  const handleCreate = async () => {
    if (!newName.trim()) return
    setSaving(true)
    try {
      const payload = { [config.nameKey]: newName.trim(), product_line: newProductLine, is_active: true }
      if (config.endpoint === '/settings/addons') payload.sort_order = 0
      const res = await api.post(config.endpoint, payload)
      setItems((prev) => [...prev, res.data])
      setNewName('')
    } catch (e) {
      alert(`등록 실패: ${e.message}`)
    } finally {
      setSaving(false)
    }
  }

  const handleToggleActive = async (item) => {
    const id = item[config.idKey]
    try {
      const endpoint = `${config.endpoint}/${id}`
      await api.put(endpoint, { is_active: !item.is_active })
      setItems((prev) => prev.map((i) => (i[config.idKey] === id ? { ...i, is_active: !i.is_active } : i)))
    } catch (e) {
      alert(`변경 실패: ${e.message}`)
    }
  }

  return (
    <div className="page">
      <h1 className="page-title">{config.title}</h1>

      <div className="card">
        <div style={{ display: 'flex', gap: 10, marginBottom: 16 }}>
          <input
            type="text"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            placeholder={config.nameLabel}
            style={{ flex: 1 }}
          />
          <select value={newProductLine} onChange={(e) => setNewProductLine(e.target.value)}>
            <option value="Lite">Lite</option>
            <option value="Pro">Pro</option>
          </select>
          <button onClick={handleCreate} disabled={saving}>추가</button>
        </div>

        {loading ? <p>로딩 중...</p> : (
          <table className="table">
            <thead>
              <tr>
                <th>{config.nameLabel}</th>
                <th>구분</th>
                <th>활성</th>
                <th>관리</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item[config.idKey]} style={{ opacity: item.is_active ? 1 : 0.5 }}>
                  <td>{item[config.nameKey]}</td>
                  <td>{config.extra(item)}</td>
                  <td>
                    <span style={{
                      padding: '2px 8px', borderRadius: 4, fontSize: 12,
                      background: item.is_active ? '#dcfce7' : '#f3f4f6',
                      color: item.is_active ? '#16a34a' : '#888',
                    }}>
                      {item.is_active ? '활성' : '비활성'}
                    </span>
                  </td>
                  <td>
                    <button
                      onClick={() => handleToggleActive(item)}
                      style={{ background: item.is_active ? '#ea580c' : '#16a34a', fontSize: 12, padding: '4px 10px' }}
                    >
                      {item.is_active ? '비활성화' : '활성화'}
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
