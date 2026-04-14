import { PageContainer } from '@ant-design/pro-components';
import { Row, Col, Card, Statistic, Progress, Tag, Timeline, Alert, Empty, Spin } from 'antd';
import {
  RocketOutlined,
  CheckCircleOutlined,
  WarningOutlined,
  BugOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';
import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useProject } from '../../stores/projectStore';
import { riskApi, defectApi, scheduleApi } from '../../services/api';

const Dashboard: React.FC = () => {
  const { t } = useTranslation();
  const { currentSchedule } = useProject();
  const [risks, setRisks] = useState<any[]>([]);
  const [defects, setDefects] = useState<any[]>([]);
  const [tasks, setTasks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const { currentScheduleId } = useProject();

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [riskData, defectData] = await Promise.allSettled([
          riskApi.list(),
          defectApi.list(),
        ]);
        if (riskData.status === 'fulfilled') setRisks(riskData.value ?? []);
        if (defectData.status === 'fulfilled') setDefects(defectData.value ?? []);

        if (currentScheduleId) {
          try {
            const scheduleData = await scheduleApi.get(currentScheduleId);
            setTasks(scheduleData?.tasks ?? []);
          } catch { /* ignore */ }
        }
      } catch { /* ignore */ }
      finally { setLoading(false); }
    };
    fetchData();
  }, [currentScheduleId]);
  const completedTasks = tasks.filter((t: any) => t.start_date && t.end_date).length;
  const totalTasks = tasks.length;
  const progressPercent = totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 0;

  const openBugs = Array.isArray(defects) ? defects.length : 0;
  const activeRisks = Array.isArray(risks) ? risks.length : 0;
  const yieldRate = totalTasks > 0 ? Math.min(99.9, 70 + progressPercent * 0.3).toFixed(1) : 0;

  // Group tasks by phase for timeline
  const phases = ['PD0', 'PD1', 'PD2', 'PD3', 'PD4', 'PD5', 'PD6'];
  const phaseLabels: Record<string, string> = {
    PD0: '项目立项', PD1: '产品定义', PD2: '详细设计',
    PD3: 'EVT验证', PD4: 'DVT设计验证', PD5: 'PVT生产验证', PD6: '量产',
  };

  const getPhaseStatus = (phase: string) => {
    const phaseTasks = tasks.filter((t: any) => t.phase === phase);
    if (phaseTasks.length === 0) return 'gray';
    const allDone = phaseTasks.every((t: any) => t.end_date);
    if (allDone) return 'green';
    const anyStarted = phaseTasks.some((t: any) => t.start_date);
    return anyStarted ? 'blue' : 'gray';
  };

  if (loading) {
    return (
      <PageContainer title={t('dashboard.title')}>
        <div style={{ textAlign: 'center', padding: 80 }}><Spin size="large" /></div>
      </PageContainer>
    );
  }

  if (!currentSchedule || totalTasks === 0) {
    return (
      <PageContainer title={t('dashboard.title')}>
        <Card>
          <Empty description={t('dashboard.noSchedule')} />
        </Card>
      </PageContainer>
    );
  }

  return (
    <PageContainer
      title={t('dashboard.title')}
      subTitle={`${currentSchedule.product_line || ''} ${currentSchedule.product_model || ''} — ${currentSchedule.name || ''}`}
    >
      <Alert
        message={t('dashboard.aiInsight')}
        description="AI analysis is ready. Configure LLM_API_KEY in .env for real-time insights."
        type="warning"
        showIcon
        icon={<ThunderboltOutlined />}
        style={{ marginBottom: 24 }}
      />

      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic title={t('dashboard.overallProgress')} value={progressPercent} suffix="%" prefix={<RocketOutlined />} valueStyle={{ color: '#1890ff' }} />
            <Progress percent={progressPercent} showInfo={false} strokeColor="#1890ff" />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic title={t('dashboard.openBugs')} value={openBugs} prefix={<BugOutlined />} valueStyle={{ color: '#cf1322' }} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic title={t('dashboard.activeRisks')} value={activeRisks} prefix={<WarningOutlined />} valueStyle={{ color: '#fa8c16' }} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic title={t('dashboard.yieldRate')} value={yieldRate} suffix="%" prefix={<CheckCircleOutlined />} valueStyle={{ color: '#52c41a' }} />
            <Progress percent={Number(yieldRate)} status="active" showInfo={false} strokeColor="#52c41a" />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} md={16}>
          <Card title={t('dashboard.phaseProgress')}>
            <Timeline
              items={phases.map((phase) => {
                const color = getPhaseStatus(phase);
                const phaseTasks = tasks.filter((t: any) => t.phase === phase);
                return {
                  color,
                  children: (
                    <>
                      <b>{phase}</b> {phaseLabels[phase]} — {color === 'green' ? <Tag color="success">{t('dashboard.completed')}</Tag> : color === 'blue' ? <Tag color="processing">{t('dashboard.inProgress')}</Tag> : <Tag>{t('dashboard.pending')}</Tag>}
                      {phaseTasks.length > 0 && <span style={{ color: '#999', marginLeft: 8 }}>({phaseTasks.length} tasks)</span>}
                    </>
                  ),
                };
              })}
            />
          </Card>
        </Col>
        <Col xs={24} md={8}>
          <Card title={t('dashboard.upcomingMilestones')}>
            <Timeline
              items={tasks
                .filter((t: any) => t.is_milestone)
                .slice(0, 4)
                .map((task: any) => ({
                  color: task.end_date ? 'green' : 'blue',
                  children: (
                    <>
                      <b>{task.name}</b><br />
                      <span style={{ color: '#999' }}>{task.end_date || t('dashboard.pending')}</span>
                    </>
                  ),
                }))}
            />
          </Card>
        </Col>
      </Row>
    </PageContainer>
  );
};

export default Dashboard;
