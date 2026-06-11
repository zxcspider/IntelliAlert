import React from 'react';
import { Layout as AntLayout, Menu, Dropdown, Button } from 'antd';
import {
  DashboardOutlined, AlertOutlined, BellOutlined, SoundOutlined,
  FileTextOutlined, ApartmentOutlined, BookOutlined,
  UserOutlined, LogoutOutlined, TeamOutlined, AuditOutlined
} from '@ant-design/icons';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const { Header, Content } = AntLayout;

const AppLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuth();

  const menuItems = [
    { key: '/', icon: <DashboardOutlined />, label: '仪表盘' },
    { key: '/events', icon: <AlertOutlined />, label: '告警事件流' },
    { key: '/settings/notification', icon: <BellOutlined />, label: '通知配置' },
    { key: '/silence-rules', icon: <SoundOutlined />, label: '静默规则' },
    { key: '/reports', icon: <FileTextOutlined />, label: '报告历史' },
    { key: '/topology', icon: <ApartmentOutlined />, label: '服务拓扑' },
    { key: '/knowledge', icon: <BookOutlined />, label: '知识库' },
  ];

  if (user?.role === 'admin') {
    menuItems.push(
      { key: '/users', icon: <TeamOutlined />, label: '用户管理' },
      { key: '/audit-logs', icon: <AuditOutlined />, label: '审计日志' }
    );
  }

  const userMenuItems = [
    { key: 'logout', icon: <LogoutOutlined />, label: '退出登录', onClick: logout }
  ];

  return (
    <AntLayout style={{ minHeight: '100vh', background: 'transparent' }}>
      <Header style={{
        display: 'flex',
        alignItems: 'center',
        padding: '0 24px',
        justifyContent: 'space-between',
        background: 'rgba(10, 20, 40, 0.9)',
        backdropFilter: 'blur(10px)',
        borderBottom: '1px solid rgba(0, 200, 255, 0.2)',
        boxShadow: '0 0 20px rgba(0, 200, 255, 0.1)',
        position: 'sticky',
        top: 0,
        zIndex: 100,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', flex: 1 }}>
          <h1 style={{
            color: '#fff',
            margin: '0 24px 0 0',
            fontSize: 18,
            whiteSpace: 'nowrap',
            textShadow: '0 0 10px rgba(0, 200, 255, 0.5)',
          }}>
            🚨 IntelliAlert
          </h1>
          <Menu
            theme="dark"
            mode="horizontal"
            selectedKeys={[location.pathname]}
            items={menuItems}
            onClick={({ key }) => navigate(key)}
            style={{
              flex: 1,
              background: 'transparent',
              borderBottom: 'none',
            }}
          />
        </div>
        {user && (
          <Dropdown menu={{ items: userMenuItems }}>
            <Button type="text" style={{ color: '#00d4ff' }}>
              <UserOutlined /> {user.username}
            </Button>
          </Dropdown>
        )}
      </Header>
      <Content style={{ padding: 24, position: 'relative', zIndex: 1 }}>
        {children}
      </Content>
    </AntLayout>
  );
};

export default AppLayout;