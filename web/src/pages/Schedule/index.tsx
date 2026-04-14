import { PageContainer } from '@ant-design/pro-components';
import { ProTable } from '@ant-design/pro-components';
import type { ProColumns, ActionType } from '@ant-design/pro-components';
import { Tag, Button, message, Spin, Select } from 'antd';
import { EditOutlined, DownloadOutlined, RobotOutlined, ReloadOutlined } from '@ant-design/icons';
import { useState, useEffect, useRef } from 'react';
import { useTranslation } from 'react-i18next';
import { ModalForm, ProFormText, ProFormDigit, ProFormTextArea } from '@ant-design/pro-components';
import { useProject } from '../../stores/projectStore';
import { scheduleApi, agentApi } from '../../services/api';

interface TaskRecord {
  id: string;
  task_index: number;
  name: string;
  phase: string;
  start_date: string;
  end_date: string;
  duration_days: number;
  dependencies: string[];
  assignees: string[];
  resource: string;
  is_critical: boolean;
  is_milestone: boolean;
  notes: string;
}

const phaseColorMap: Record<string, string> = {
  PD0: '#FFF2CC', PD1: '#D9EAD3', PD2: '#D0E0F0', PD3: '#FCE4D6',
  PD4: '#EAD1DC', PD5: '#CFE2F3', PD6: '#B6D7A8',
};

const Schedule: React.FC = () => {
  const { t } = useTranslation();
  const { schedules, currentScheduleId, switchSchedule, currentSchedule, loading: projectLoading } = useProject();
  const [tasks, setTasks] = useState<TaskRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [aiLoading, setAiLoading] = useState(false);
  const [editModalOpen, setEditModalOpen] = useState(false);
  const [editingTask, setEditingTask] = useState<TaskRecord | null>(null);
  const actionRef = useRef<ActionType>(null);

  const fetchTasks = async () => {
    if (!currentScheduleId) return;
    setLoading(true);
    try {
      const data = await scheduleApi.get(currentScheduleId);
      setTasks(data?.tasks ?? []);
    } catch {
      message.error('Failed to load schedule');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchTasks(); }, [currentScheduleId]);

  const handleExportExcel = async () => {
    if (!currentScheduleId) return;
    try {
      const res: any = await scheduleApi.exportExcel(currentScheduleId);
      const url = window.URL.createObjectURL(new Blob([res]));
      const a = document.createElement('a');
      a.href = url;
      a.download = `schedule_${currentSchedule?.name ?? 'export'}.xlsx`;
      a.click();
      window.URL.revokeObjectURL(url);
      message.success('Exported successfully');
    } catch {
      message.error('Export failed');
    }
  };

  const handleAiOptimize = async () => {
    if (!currentSchedule) return;
    setAiLoading(true);
    try {
      const result = await agentApi.generateSchedule({
        project_type: currentSchedule.project_type,
        product_line: currentSchedule.product_line,
        product_model: currentSchedule.product_model,
        deadline: currentSchedule.deadline,
      });
      const aiTasks = result?.tasks ?? result?.data?.tasks ?? [];
      if (aiTasks.length > 0) {
        message.success(`AI generated ${aiTasks.length} tasks`);
      } else {
        message.info('AI analysis complete, no tasks returned');
      }
    } catch {
      message.error('AI optimization failed');
    } finally {
      setAiLoading(false);
    }
  };

  const handleEditTask = (record: TaskRecord) => {
    setEditingTask(record);
    setEditModalOpen(true);
  };

  const handleEditSubmit = async (values: any) => {
    // Update local state (backend update endpoint not yet available)
    setTasks((prev) => prev.map((t) => (t.id === editingTask?.id ? { ...t, ...values } : t)));
    message.success(t('schedule.editSuccess'));
    setEditModalOpen(false);
    return true;
  };

  const columns: ProColumns<TaskRecord>[] = [
    { title: t('schedule.no'), dataIndex: 'task_index', width: 60, search: false },
    {
      title: t('schedule.phase'), dataIndex: 'phase', width: 80, search: false,
      render: (_, record) => record.phase ? <Tag color={phaseColorMap[record.phase]} style={{ fontWeight: 600 }}>{record.phase}</Tag> : null,
    },
    { title: t('schedule.task'), dataIndex: 'name', ellipsis: true, width: 240 },
    {
      title: t('schedule.duration'), dataIndex: 'duration_days', width: 80, search: false,
      render: (_, record) => (record.duration_days > 0 ? `${record.duration_days}d` : '-'),
    },
    { title: t('schedule.start'), dataIndex: 'start_date', width: 110, search: false, valueType: 'date' },
    { title: t('schedule.end'), dataIndex: 'end_date', width: 110, search: false, valueType: 'date' },
    {
      title: t('schedule.owner'), dataIndex: 'assignees', width: 110, search: false,
      render: (_, record) => record.assignees?.join(', ') ?? '',
    },
    {
      title: t('schedule.critical'), dataIndex: 'is_critical', width: 80, search: false,
      render: (_, record) => record.is_critical ? <Tag color="red">{t('schedule.critical')}</Tag> : null,
    },
    {
      title: t('schedule.milestone'), dataIndex: 'is_milestone', width: 80, search: false,
      render: (_, record) => record.is_milestone ? <Tag color="gold">{t('schedule.milestone')}</Tag> : null,
    },
    {
      title: t('schedule.dependencies'), dataIndex: 'dependencies', width: 120, search: false,
      render: (_, record) => record.dependencies?.join(', ') ?? '',
    },
    { title: t('schedule.notes'), dataIndex: 'notes', width: 160, search: false, ellipsis: true },
    {
      title: t('common.actions'), valueType: 'option', width: 80, fixed: 'right',
      render: (_, record) => [
        <Button key="edit" type="link" size="small" icon={<EditOutlined />} onClick={() => handleEditTask(record)}>
          {t('common.edit')}
        </Button>,
      ],
    },
  ];

  return (
    <>
      <PageContainer
        title={t('schedule.title')}
        subTitle={currentSchedule ? `${currentSchedule.product_line} ${currentSchedule.product_model}` : ''}
        extra={[
          <Select
            key="schedule-select" value={currentScheduleId} onChange={switchSchedule}
            style={{ width: 240 }} placeholder={t('schedule.selectSchedule')} loading={projectLoading}
            options={schedules.map((s) => ({ label: `${s.name} (${s.product_line} ${s.product_model})`, value: s.id }))}
          />,
          <Button key="ai" icon={<RobotOutlined />} type="primary" ghost loading={aiLoading} onClick={handleAiOptimize} disabled={!currentSchedule}>
            {t('schedule.aiOptimize')}
          </Button>,
          <Button key="export" icon={<DownloadOutlined />} onClick={handleExportExcel} disabled={!currentScheduleId}>
            {t('schedule.exportExcel')}
          </Button>,
        ]}
      >
        <Spin spinning={loading}>
          <ProTable<TaskRecord>
            columns={columns} dataSource={tasks} rowKey="id"
            search={{ labelWidth: 'auto' }} scroll={{ x: 1500 }} pagination={false}
            actionRef={actionRef}
            options={{ density: true, fullScreen: true, reload: () => fetchTasks() }}
            headerTitle={`${tasks.length} ${t('schedule.tasks')}`}
            toolBarRender={() => [
              <Button key="refresh" icon={<ReloadOutlined />} onClick={fetchTasks} disabled={!currentScheduleId}>
                {t('common.refresh')}
              </Button>,
            ]}
          />
        </Spin>
      </PageContainer>

      <ModalForm
        title={t('schedule.editTaskTitle')}
        open={editModalOpen}
        onOpenChange={setEditModalOpen}
        initialValues={editingTask ?? {}}
        onFinish={handleEditSubmit}
        modalProps={{ destroyOnClose: true }}
      >
        <ProFormText name="name" label={t('schedule.name')} rules={[{ required: true }]} />
        <ProFormDigit name="duration_days" label={t('schedule.duration')} min={1} />
        <ProFormText name="assignees" label={t('schedule.assignees')} />
        <ProFormTextArea name="notes" label={t('schedule.notes')} />
      </ModalForm>
    </>
  );
};

export default Schedule;
