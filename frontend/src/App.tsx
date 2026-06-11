import React from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import EventStream from './pages/EventStream';
import EventDetail from './pages/EventDetail';
import NotificationSettings from './pages/NotificationSettings';
import SilenceRules from './pages/SilenceRules';
import ReportHistory from './pages/ReportHistory';
import Topology from './pages/Topology';
import KnowledgeBase from './pages/KnowledgeBase';
import Login from './pages/Login';
import UserManagement from './pages/UserManagement';
import AuditLogs from './pages/AuditLogs';
import { Spin } from 'antd';

// 需要认证才能访问的页面
const PrivateRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { token, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!token) {
    // 未登录，重定向到登录页，并保存来源路径以便登录后跳回
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <>{children}</>;
};

// 需要管理员权限的页面
const AdminRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!user || user.role !== 'admin') {
    // 非管理员，重定向到首页
    return <Navigate to="/" replace />;
  }

  return <>{children}</>;
};

const AppRoutes: React.FC = () => (
  <Routes>
    {/* 公共路由：登录页 */}
    <Route path="/login" element={<Login />} />

    {/* 需要认证的路由 */}
    <Route path="/" element={<PrivateRoute><Layout><Dashboard /></Layout></PrivateRoute>} />
    <Route path="/events" element={<PrivateRoute><Layout><EventStream /></Layout></PrivateRoute>} />
    <Route path="/events/:id" element={<PrivateRoute><Layout><EventDetail /></Layout></PrivateRoute>} />
    <Route path="/settings/notification" element={<PrivateRoute><Layout><NotificationSettings /></Layout></PrivateRoute>} />
    <Route path="/silence-rules" element={<PrivateRoute><Layout><SilenceRules /></Layout></PrivateRoute>} />
    <Route path="/reports" element={<PrivateRoute><Layout><ReportHistory /></Layout></PrivateRoute>} />
    <Route path="/topology" element={<PrivateRoute><Layout><Topology /></Layout></PrivateRoute>} />
    <Route path="/knowledge" element={<PrivateRoute><Layout><KnowledgeBase /></Layout></PrivateRoute>} />

    {/* 需要管理员权限的路由 */}
    <Route path="/users" element={<AdminRoute><Layout><UserManagement /></Layout></AdminRoute>} />
    <Route path="/audit-logs" element={<AdminRoute><Layout><AuditLogs /></Layout></AdminRoute>} />
  </Routes>
);

const App: React.FC = () => (
  <AuthProvider>
    <AppRoutes />
  </AuthProvider>
);

export default App;