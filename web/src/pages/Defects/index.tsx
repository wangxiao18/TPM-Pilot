import { PageContainer } from '@ant-design/pro-components';
import { ProTable } from '@ant-design/pro-components';
import type { ProColumns } from '@ant-design/pro-components';
import { Tag, Button, message, Spin } from 'antd';
import { ModalForm, ProFormTextArea, ProFormSelect } from '@ant-design/pro-components';
import { PlusOutlined, RobotOutlined, ReloadOutlined } from '@ant-design/icons';
import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useProject } from '../../stores/projectStore';
import { defectApi } from '../../services/api';

interface DefectRecord {
  id: string;
  title: string;
  description: string;
  found_in_phase: string;
  environment: string;
  severity: string;
  priority: string;
  status: string;
  assignees: string[];
  created_at: string;
  updated_at: string;
}

const severityColor: Record<string, string> = { high: '#cf1322', medium: '#fa8c16', low: '#52c41a' };
const statusColorMap: Record<string, string> = { open: 'processing', investigating: 'warning', resolved: 'cyan', closed: 'success' };

const Defects: React.FC = () => {
  const { t } = useTranslation();
  const { currentSchedule } = useProject();
  const [defects, setDefects] = useState<DefectRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [reportOpen, setReportOpen] = useState(false);
  const [analyzeLoading, setAnalyzeLoading] = useState(false);

  const fetchDefects = async () => {
    setLoading(true);
    try {
      const data = await defectApi.list();
      setDefects(Array.isArray(data) ? data : []);
    } catch {
      message.error('Failed to load defects');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchDefects(); }, []);

  const handleAnalyze = async (record?: DefectRecord) => {
    setAnalyzeLoading(true);
    try {
      const result = await defectApi.analyze({
        title: record?.title ?? '',
        description: record?.description ?? '',
        found_in_phase: record?.found_in_phase ?? currentSchedule?.project_type,
        severity: record?.severity ?? 'medium',
        product_line: currentSchedule?.product_line,
        product_model: currentSchedule?.product_model,
      });
      const rootCauses = result?.root_causes ?? result?.data?.root_causes ?? [];
      const solutions = result?.solutions ?? result?.data?.solutions ?? [];
      message.success(`Found ${rootCauses.length} root causes, ${solutions.length} solutions`);
    } catch {
      message.error('AI analysis failed');
    } finally {
      setAnalyzeLoading(false);
    }
  };

  const handleReport = async (values: Record<string, string>) => {
    try {
      await defectApi.analyze({
        title: values.title,
        description: values.description,
        found_in_phase: values.found_in_phase,
        severity: values.severity ?? 'medium',
        product_line: currentSchedule?.product_line,
        product_model: currentSchedule?.product_model,
      });
      message.success('Bug reported and analyzed');
      fetchDefects();
    } catch {
      message.error('Failed to report bug');
    }
    setReportOpen(false);
  };

  const columns: ProColumns<DefectRecord>[] = [
    { title: 'ID', dataIndex: 'id', width: 80, search: false, ellipsis: true },
    { title: t('defects.defectTitle'), dataIndex: 'title', width: 220, ellipsis: true },
    {
      title: t('defects.severity'), dataIndex: 'severity', width: 90, valueType: 'select',
      valueEnum: { high: { text: 'High', status: 'Error' }, medium: { text: 'Medium', status: 'Warning' }, low: { text: 'Low' } },
      render: (_, record) => <Tag color={severityColor[record.severity]}>{record.severity}</Tag>,
    },
    { title: t('defects.phase'), dataIndex: 'found_in_phase', width: 80, valueType: 'select', valueEnum: { EVT: { text: 'EVT' }, DVT: { text: 'DVT' }, PVT: { text: 'PVT' }, SIT: { text: 'SIT' } } },
    { title: t('defects.environment'), dataIndex: 'environment', width: 100, search: false },
    {
      title: t('defects.status'), dataIndex: 'status', width: 120, valueType: 'select',
      valueEnum: { open: { text: 'Open' }, investigating: { text: 'Investigating' }, resolved: { text: 'Resolved' }, closed: { text: 'Closed' } },
      render: (_, record) => <Tag color={statusColorMap[record.status]}>{record.status}</Tag>,
    },
    { title: t('schedule.owner'), dataIndex: 'assignees', width: 100, search: false, render: (_, record) => record.assignees?.join(', ') ?? '' },
    { title: t('defects.createdAt'), dataIndex: 'created_at', width: 160, search: false, valueType: 'dateTime' },
    {
      title: t('common.actions'), valueType: 'option', width: 120, fixed: 'right',
      render: (_, record) => [
        <Button key="analyze" type="link" size="small" icon={<RobotOutlined />} loading={analyzeLoading} onClick={() => handleAnalyze(record)}>
          {t('defects.aiAnalyze')}
        </Button>,
      ],
    },
  ];

  return (
    <PageContainer
      title={t('defects.title')}
      extra={[
        <Button key="ai" icon={<RobotOutlined />} type="primary" ghost loading={analyzeLoading} onClick={() => handleAnalyze()} disabled={defects.length === 0}>
          {t('defects.aiAnalyzeAll')}
        </Button>,
        <Button key="add" icon={<PlusOutlined />} type="primary" onClick={() => setReportOpen(true)}>
          {t('defects.reportDefect')}
        </Button>,
        <Button key="refresh" icon={<ReloadOutlined />} onClick={fetchDefects}>{t('common.refresh')}</Button>,
      ]}
    >
      <Spin spinning={loading}>
        <ProTable<DefectRecord>
          columns={columns} dataSource={defects} rowKey="id"
          search={{ labelWidth: 'auto' }} scroll={{ x: 1200 }} pagination={false}
          headerTitle={`${defects.filter((d) => d.severity === 'high').length} critical, ${defects.filter((d) => d.status === 'open').length} open`}
        />
      </Spin>
      <ModalForm
        title={t('defects.reportDefectTitle')}
        open={reportOpen}
        onOpenChange={setReportOpen}
        onFinish={handleReport}
        width={600}
      >
        <ProFormTextArea name="title" label={t('defects.defectTitle')} rules={[{ required: true }]} />
        <ProFormTextArea name="description" label={t('defects.description')} rules={[{ required: true }]} />
        <ProFormSelect name="found_in_phase" label={t('defects.phase')} options={['EVT', 'DVT', 'PVT', 'SIT']} rules={[{ required: true }]} />
        <ProFormSelect name="severity" label={t('defects.severity')} options={['high', 'medium', 'low']} rules={[{ required: true }]} />
        <ProFormTextArea name="environment" label={t('defects.environment')} />
      </ModalForm>
    </PageContainer>
  );
};

export default Defects;
