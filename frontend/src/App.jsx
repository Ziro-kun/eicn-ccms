import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import TaskList from './pages/Task/TaskList'
import TaskCreate from './pages/Task/TaskCreate'
import CustomerList from './pages/Customer/CustomerList'
import CustomerDetail from './pages/Customer/CustomerDetail'
import LineList from './pages/Line/LineList'
import PBXStatus from './pages/Line/PBXStatus'
import ExtensionSearch from './pages/Line/ExtensionSearch'
import CloseList from './pages/Close/CloseList'
import DeletionManagement from './pages/Close/DeletionManagement'
import StatisticsSummary from './pages/Statistics/StatisticsSummary'
import MonthlyTrends from './pages/Statistics/MonthlyTrends'
import SalesRanking from './pages/Statistics/SalesRanking'
import MonthlyReports from './pages/Statistics/MonthlyReports'
import SettingsCategories from './pages/Settings/SettingsCategories'
import SettingsAgencies from './pages/Settings/SettingsAgencies'
import SettingsContacts from './pages/Settings/SettingsContacts'
import SettingsPBXSets from './pages/Settings/SettingsPBXSets'
import './App.css'

export default function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />

          <Route path="/tasks" element={<TaskList />} />
          <Route path="/tasks/create" element={<TaskCreate />} />

          <Route path="/customers" element={<CustomerList />} />
          <Route path="/customers/create" element={<CustomerDetail />} />
          <Route path="/customers/:id" element={<CustomerDetail />} />

          <Route path="/lines" element={<LineList />} />
          <Route path="/lines/pbx-status" element={<PBXStatus />} />
          <Route path="/lines/extension-search" element={<ExtensionSearch />} />

          <Route path="/close/closed" element={<CloseList />} />
          <Route path="/close/deletion" element={<DeletionManagement />} />

          <Route path="/statistics/summary" element={<StatisticsSummary />} />
          <Route path="/statistics/monthly" element={<MonthlyTrends />} />
          <Route path="/statistics/products" element={<StatisticsSummary />} />
          <Route path="/statistics/industry" element={<StatisticsSummary />} />
          <Route path="/statistics/ranking" element={<SalesRanking />} />
          <Route path="/statistics/reports" element={<MonthlyReports />} />

          <Route path="/settings/categories" element={<SettingsCategories />} />
          <Route path="/settings/close-reasons" element={<SettingsCategories />} />
          <Route path="/settings/addons" element={<SettingsCategories />} />
          <Route path="/settings/agencies" element={<SettingsAgencies />} />
          <Route path="/settings/contacts" element={<SettingsContacts />} />
          <Route path="/settings/pbx-sets" element={<SettingsPBXSets />} />
        </Routes>
      </Layout>
    </Router>
  )
}
