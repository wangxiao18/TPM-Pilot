import { PageContainer } from '@ant-design/pro-components';
import { ProTable } from '@ant-design/pro-components';
import type { ProColumns } from '@ant-design/pro-components';
import { Tag, Button, message, Spin } from 'antd';
import { ModalForm, ProFormTextArea, ProFormSelect } from '@ant-design/pro-components';
import { PlusOutlined, RobotOutlined, ReloadOutlined } from '@ant-design/icons';
import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useProject } from '../../stores/projectStore';
import { riskApi } from '../../services/api';

interface RiskRecord {
  id: string;
  risk_type: string;
  title: string;
  description: string;
  severity: string;
  probability: string;
  impact: string;
  suggested_actions: string[];
  status: string;
  assignees: string[];
  created_at: string;
  updated_at: string;
}

const riskLevelColor: Record<string, string> = { low: 'green', medium: 'orange', high: 'red' };

const Risks: React.FC = () => {
  const { t } = useTranslation();
  const { currentSchedule } = useProject();
  const [risks, setRisks] = useState<RiskRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [analyzeLoading, setAnalyzeLoading] = useState(false);

  const fetchRisks = async () => {
    setLoading(true);
    try {
      const data = await riskApi.list();
      setRisks(Array.isArray(data) ? data : []);
    } catch {
      message.error('Failed to load risks');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchRisks(); }, []);

  const handleAnalyze = async () => {
    if (!currentSchedule) {
      message.warning('Please select a schedule first');
      return;
    }
    setAnalyzeLoading(true);
    try {
      const result = await riskApi.analyze({
        design_description: `${currentSchedule.product_line} ${currentSchedule.product_model} NPI project`,
        product_line: currentSchedule.product_line,
        product_model: currentSchedule.product_model,
      });
      const newRisks = result?.risks ?? result?.data?.risks ?? [];
      message.success(`AI analyzed and found ${newRisks.length} risks`);
      fetchRisks();
    } catch {
      message.error('AI risk analysis failed');
    } finally {
      setAnalyzeLoading(false);
    }
  };

  const columns: ProColumns<RiskRecord>[] = [
    { title: 'ID', dataIndex: 'id', width: 80, search: false, ellipsis: true },
    { title: t('risks.title_field'), dataIndex: 'title', width: 200, ellipsis: true },
    { title: t('risks.riskType'), dataIndex: 'risk_type', width: 100 },
    { title: t('risks.description'), dataIndex: 'description', width: 240, search: false, ellipsis: true },
    {
      title: t('risks.severity'), dataIndex: 'severity', width: 90, valueType: 'select',
      valueEnum: { low: { text: 'Low' }, medium: { text: 'Medium' }, high: { text: 'High' } },
      render: (_, record) => <Tag color={riskLevelColor[record.severity]}>{record.severity}</Tag>,
    },
    {
      title: 'Probability', dataIndex: 'probability', width: 100, valueType: 'select',
      valueEnum: { low: { text: 'Low' }, medium: { text: 'Medium' }, high: { text: 'High' } },
      render: (_, record) => <Tag color={riskLevelColor[record.probability]}>{record.probability}</Tag>,
    },
    { title: t('risks.impact'), dataIndex: 'impact', width: 200, search: false, ellipsis: true },
    {
      title: 'Actions', dataIndex: 'suggested_actions', width: 240, search: false,
      render: (_, record) =>
        record.suggested_actions?.length > 0
          ? record.suggested_actions.map((a, i) => <Tag key={i} style={{ marginBottom: 4 }}>{a}</Tag>)
          : null,
    },
    {
      title: t('risks.status'), dataIndex: 'status', width: 90, valueType: 'select',
      valueEnum: { open: { text: 'Open', status: 'Processing' }, mitigating: { text: 'Mitigating', status: 'Warning' }, closed: { text: 'Closed', status: 'Success' } },
      render: (_, record) => <Tag color={record.status === 'closed' ? 'green' : record.status === 'mitigating' ? 'orange' : 'blue'}>{record.status}</Tag>,
    },
    { title: t('schedule.owner'), dataIndex: 'assignees', width: 100, search: false, render: (_, record) => record.assignees?.join(', ') ?? '' },
  ];

  return (
    <PageContainer
      title={t('risks.title')}
      extra={[
        <Button key="ai" icon={<RobotOutlined />} type="primary" ghost loading={analyzeLoading} onClick={handleAnalyze}>
          {t('risks.aiAnalyze')}
        </Button>,
        <Button key="add" icon={<PlusOutlined />} type="primary" onClick={() => setModalOpen(true)}>
          {t('risks.addRisk')}
        </Button>,
        <Button key="refresh" icon={<ReloadOutlined />} onClick={fetchRisks}>{t('common.refresh')}</Button>,
      ]}
    >
      <Spin spinning={loading}>
        <ProTable<RiskRecord>
          columns={columns} dataSource={risks} rowKey="id"
          search={{ labelWidth: 'auto' }} scroll={{ x: 1600 }} pagination={false}
          headerTitle={`${risks.filter((r) => r.severity === 'high').length} high risks`}
        />
      </Spin>
      <ModalForm
        title={t('risks.addRiskTitle')}
        open={modalOpen}
        onOpenChange={setModalOpen}
        onFinish={async (values: Record<string, string>) => {
          try {
            await riskApi.analyze({
              design_description: values.description,
              risk_types: values.risk_type ? [values.risk_type] : undefined,
            });
            message.success('Risk analysis submitted');
            fetchRisks();
          } catch {
            message.error('Failed to submit risk');
          }
          setModalOpen(false);
        }}
        width={600}
      >
        <ProFormTextArea name="description" label={t('risks.description')} rules={[{ required: true }]} />
        <ProFormSelect name="risk_type" label={t('risks.riskType')} options={['structural', 'thermal', 'reliability', 'emc', 'cosmetic']} />
        <ProFormSelect name="severity" label={t('risks.severity')} options={['low', 'medium', 'high']} rules={[{ required: true }]} />
      </ModalForm>
    </PageContainer>
  );
};

export default Risks;
