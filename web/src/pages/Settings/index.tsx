import { PageContainer } from '@ant-design/pro-components';
import { Card, Descriptions, Radio, message, Spin } from 'antd';
import { UserOutlined, GlobalOutlined } from '@ant-design/icons';
import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { authApi } from '../../services/api';

const Settings: React.FC = () => {
  const { t, i18n } = useTranslation();
  const [user, setUser] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const data = await authApi.me();
        setUser(data);
        localStorage.setItem('user', JSON.stringify(data));
      } catch {
        // Use cached user from localStorage
        const cached = localStorage.getItem('user');
        if (cached) {
          try { setUser(JSON.parse(cached)); } catch { /* ignore */ }
        }
      } finally {
        setLoading(false);
      }
    };
    fetchUser();
  }, []);

  const handleLanguageChange = (lang: string) => {
    i18n.changeLanguage(lang);
    localStorage.setItem('language', lang);
    message.success(t('settings.languageChanged'));
    setTimeout(() => window.location.reload(), 800);
  };

  return (
    <PageContainer title={t('settings.title')}>
      <Spin spinning={loading}>
        <Card title={<><UserOutlined /> {t('settings.userProfile')}</>} style={{ marginBottom: 24 }}>
          <Descriptions column={2}>
            <Descriptions.Item label={t('settings.username')}>{user?.username || '-'}</Descriptions.Item>
            <Descriptions.Item label={t('settings.displayName')}>{user?.display_name || '-'}</Descriptions.Item>
            <Descriptions.Item label={t('settings.email')}>{user?.email || '-'}</Descriptions.Item>
            <Descriptions.Item label={t('settings.role')}>{user?.role || '-'}</Descriptions.Item>
            <Descriptions.Item label={t('settings.department')}>{user?.department || '-'}</Descriptions.Item>
          </Descriptions>
        </Card>

        <Card title={<><GlobalOutlined /> {t('settings.language')}</>}>
          <Radio.Group
            value={i18n.language}
            onChange={(e) => handleLanguageChange(e.target.value)}
            size="large"
          >
            <Radio.Button value="zh">{t('settings.chinese')}</Radio.Button>
            <Radio.Button value="en">{t('settings.english')}</Radio.Button>
          </Radio.Group>
        </Card>
      </Spin>
    </PageContainer>
  );
};

export default Settings;
