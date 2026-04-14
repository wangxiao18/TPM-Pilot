import { BrowserRouter, Routes, Route, Navigate, Outlet, useLocation } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import enUS from 'antd/locale/en_US';
import { useTranslation } from 'react-i18next';
import { ProjectProvider } from './stores/projectStore';
import MainLayout from './layouts/MainLayout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Schedule from './pages/Schedule';
import Materials from './pages/Materials';
import Risks from './pages/Risks';
import Defects from './pages/Defects';
import SIT from './pages/SIT';
import Settings from './pages/Settings';
import './locales';
import './App.css';

const RequireAuth = () => {
  const token = localStorage.getItem('token');
  const location = useLocation();
  if (!token) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }
  return <Outlet />;
};

function App() {
  const { i18n } = useTranslation();
  const antLocale = i18n.language === 'en' ? enUS : zhCN;

  return (
    <ConfigProvider
      locale={antLocale}
      theme={{
        token: {
          colorPrimary: '#E2231A',
          borderRadius: 6,
        },
      }}
    >
      <ProjectProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/" element={<RequireAuth />}>
              <Route element={<MainLayout />}>
                <Route index element={<Dashboard />} />
                <Route path="schedule" element={<Schedule />} />
                <Route path="materials" element={<Materials />} />
                <Route path="risks" element={<Risks />} />
                <Route path="defects" element={<Defects />} />
                <Route path="sit" element={<SIT />} />
                <Route path="settings" element={<Settings />} />
              </Route>
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </ProjectProvider>
    </ConfigProvider>
  );
}

export default App;
