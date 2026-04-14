import React, { useState } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { ProLayout } from '@ant-design/pro-components';
import type { MenuDataItem } from '@ant-design/pro-components';
import {
  DashboardOutlined,
  ScheduleOutlined,
  InboxOutlined,
  AlertOutlined,
  BugOutlined,
  ExperimentOutlined,
  SettingOutlined,
  LogoutOutlined,
  GlobalOutlined,
} from '@ant-design/icons';
import { Dropdown, Spin, Tooltip } from 'antd';
import { useTranslation } from 'react-i18next';

const MainLayout: React.FC = () => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const [loading, setLoading] = useState(false);

  const menuData: MenuDataItem[] = [
    { path: '/', name: t('menu.dashboard'), icon: <DashboardOutlined /> },
    { path: '/schedule', name: t('menu.schedule'), icon: <ScheduleOutlined /> },
    { path: '/materials', name: t('menu.materials'), icon: <InboxOutlined /> },
    { path: '/risks', name: t('menu.risks'), icon: <AlertOutlined /> },
    { path: '/defects', name: t('menu.defects'), icon: <BugOutlined /> },
    { path: '/sit', name: t('menu.sit'), icon: <ExperimentOutlined /> },
  ];

  const handleMenuClick = (path: string) => {
    setLoading(true);
    navigate(path);
    setTimeout(() => setLoading(false), 200);
  };

  const toggleLanguage = () => {
    const next = i18n.language === 'zh' ? 'en' : 'zh';
    i18n.changeLanguage(next);
    localStorage.setItem('language', next);
    setTimeout(() => window.location.reload(), 100);
  };

  // Get user display name from localStorage
  const getUserDisplayName = () => {
    try {
      const cached = localStorage.getItem('user');
      if (cached) return JSON.parse(cached)?.display_name;
    } catch { /* ignore */ }
    return 'TPM Operator';
  };

  return (
    <ProLayout
      title="TPM Pilot"
      layout="mix"
      fixedHeader
      fixSiderbar
      location={{ pathname: location.pathname }}
      menuDataRender={() => menuData}
      menuItemRender={(item, dom) => (
        <a onClick={() => item.path && handleMenuClick(item.path)}>{dom}</a>
      )}
      avatarProps={{
        src: undefined,
        title: getUserDisplayName(),
        size: 'small',
        render: (_, dom) => (
          <Dropdown
            menu={{
              items: [
                { key: 'settings', icon: <SettingOutlined />, label: t('menu.settings') },
                { type: 'divider' },
                { key: 'logout', icon: <LogoutOutlined />, label: t('menu.logout'), danger: true },
              ],
              onClick: ({ key }) => {
                if (key === 'settings') {
                  handleMenuClick('/settings');
                } else if (key === 'logout') {
                  localStorage.removeItem('token');
                  localStorage.removeItem('user');
                  window.location.reload();
                }
              },
            }}
          >
            {dom}
          </Dropdown>
        ),
      }}
      headerTitleRender={(logo, title) => (
        <a onClick={() => handleMenuClick('/')}>
          {logo}
          {title}
        </a>
      )}
      actionsRender={() => [
        <Tooltip key="lang" title={i18n.language === 'zh' ? 'English' : '中文'}>
          <GlobalOutlined
            style={{ fontSize: 18, cursor: 'pointer' }}
            onClick={toggleLanguage}
          />
        </Tooltip>,
      ]}
    >
      <Spin spinning={loading} tip={t('common.loading')}>
        <Outlet />
      </Spin>
    </ProLayout>
  );
};

export default MainLayout;
