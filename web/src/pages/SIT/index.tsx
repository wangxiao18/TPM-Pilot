import { PageContainer } from '@ant-design/pro-components';
import { ProTable } from '@ant-design/pro-components';
import type { ProColumns } from '@ant-design/pro-components';
import { Tag, Card, Row, Col, Statistic, Alert } from 'antd';
import { CheckCircleOutlined, ClockCircleOutlined, BugOutlined } from '@ant-design/icons';
import { useTranslation } from 'react-i18next';

interface SITTestRecord {
  id: string;
  testType: string;
  testItem: string;
  description: string;
  priority: string;
  owner: string;
  status: string;
  defects: number;
}

const SIT: React.FC = () => {
  const { t } = useTranslation();

  const priorityColor: Record<string, string> = { P0: 'red', P1: 'orange', P2: 'green' };

  const demoTests: SITTestRecord[] = [
    { id: '1', testType: 'Functional', testItem: 'USB Interface', description: 'USB 3.2/Type-C function verification', priority: 'P0', owner: 'Test Engineer', status: 'Pending', defects: 2 },
    { id: '2', testType: 'Functional', testItem: 'HDMI Output', description: 'HDMI 2.1 video output verification', priority: 'P0', owner: 'Test Engineer', status: 'Pending', defects: 1 },
    { id: '3', testType: 'Functional', testItem: 'Wi-Fi/BT', description: 'Wireless connection stability', priority: 'P0', owner: 'Test Engineer', status: 'Pending', defects: 1 },
    { id: '4', testType: 'Functional', testItem: 'Camera/Mic', description: 'Camera quality and microphone', priority: 'P1', owner: 'Test Engineer', status: 'Pending', defects: 0 },
    { id: '5', testType: 'Functional', testItem: 'Keyboard/Touchpad', description: 'Key response and touchpad gesture', priority: 'P0', owner: 'Test Engineer', status: 'Pending', defects: 1 },
    { id: '6', testType: 'Performance', testItem: 'CPU/GPU Perf', description: 'Full load performance and throttling', priority: 'P0', owner: 'Perf Engineer', status: 'Pending', defects: 0 },
    { id: '7', testType: 'Performance', testItem: 'SSD Perf', description: 'SSD sequential/random R/W', priority: 'P1', owner: 'Perf Engineer', status: 'Pending', defects: 0 },
    { id: '8', testType: 'Compatibility', testItem: 'OS Compat', description: 'Windows 11 version compatibility', priority: 'P0', owner: 'Compat Engineer', status: 'Pending', defects: 0 },
    { id: '9', testType: 'Compatibility', testItem: 'Dock Compat', description: 'ThinkPad USB-C Dock', priority: 'P0', owner: 'Compat Engineer', status: 'Pending', defects: 0 },
    { id: '10', testType: 'Reliability', testItem: 'Temp/Humidity', description: '0~60C temp/humidity cycle 48h', priority: 'P0', owner: 'Reliability Lab', status: 'Pending', defects: 0 },
    { id: '11', testType: 'Reliability', testItem: 'Vibration', description: 'Transport vibration simulation', priority: 'P1', owner: 'Reliability Lab', status: 'Pending', defects: 0 },
    { id: '12', testType: 'Reliability', testItem: 'Drop Test', description: '26-direction free drop', priority: 'P1', owner: 'Reliability Lab', status: 'Pending', defects: 0 },
    { id: '13', testType: 'Power Mgmt', testItem: 'Standby Power', description: 'S0ix standby power consumption', priority: 'P0', owner: 'Power Engineer', status: 'Pending', defects: 0 },
    { id: '14', testType: 'Power Mgmt', testItem: 'Battery Life', description: 'MobileMark battery life test', priority: 'P0', owner: 'Power Engineer', status: 'Pending', defects: 0 },
    { id: '15', testType: 'Thermal', testItem: 'Surface Temp', description: 'Keyboard/palm rest surface temp', priority: 'P0', owner: 'Thermal Engineer', status: 'Pending', defects: 0 },
    { id: '16', testType: 'EMC', testItem: 'CE/FCC Cert', description: 'EMI/EMS compliance test', priority: 'P0', owner: 'EMC Engineer', status: 'Pending', defects: 0 },
    { id: '17', testType: 'A/V', testItem: 'Speaker Quality', description: 'Dolby Atmos audio verification', priority: 'P1', owner: 'A/V Engineer', status: 'Pending', defects: 0 },
    { id: '18', testType: 'A/V', testItem: 'Display Quality', description: 'Color gamut/brightness/uniformity', priority: 'P1', owner: 'A/V Engineer', status: 'Pending', defects: 0 },
  ];

  const total = demoTests.length;
  const p0Count = demoTests.filter((t) => t.priority === 'P0').length;
  const totalDefects = demoTests.reduce((sum, t) => sum + t.defects, 0);

  const columns: ProColumns<SITTestRecord>[] = [
    { title: 'No.', dataIndex: 'id', width: 50, search: false },
    { title: t('sit.testType'), dataIndex: 'testType', width: 100 },
    { title: t('sit.testItem'), dataIndex: 'testItem', width: 140 },
    { title: t('sit.description'), dataIndex: 'description', width: 220, search: false, ellipsis: true },
    {
      title: t('sit.priority'), dataIndex: 'priority', width: 70, search: false,
      render: (_, record) => <Tag color={priorityColor[record.priority]}>{record.priority}</Tag>,
    },
    { title: t('sit.owner'), dataIndex: 'owner', width: 120 },
    {
      title: t('sit.status'), dataIndex: 'status', width: 90, valueType: 'select',
      valueEnum: {
        Pending: { text: 'Pending', status: 'Default' },
        'In Progress': { text: 'In Progress', status: 'Processing' },
        Passed: { text: 'Passed', status: 'Success' },
        Failed: { text: 'Failed', status: 'Error' },
      },
    },
    {
      title: t('sit.defects'), dataIndex: 'defects', width: 80, search: false,
      render: (_, record) =>
        record.defects > 0 ? <Tag color="red">{record.defects}</Tag> : <Tag color="green">0</Tag>,
    },
  ];

  return (
    <PageContainer title={t('sit.title')} subTitle={t('sit.subtitle')}>
      <Alert
        message={t('common.demoNotice')}
        description={t('common.sampleData')}
        type="info"
        showIcon
        style={{ marginBottom: 16 }}
      />
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic title={t('sit.totalItems')} value={total} prefix={<CheckCircleOutlined />} />
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic title={t('sit.p0MustPass')} value={p0Count} prefix={<ClockCircleOutlined />} valueStyle={{ color: '#cf1322' }} />
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic title={t('sit.totalDefects')} value={totalDefects} prefix={<BugOutlined />} valueStyle={{ color: '#fa8c16' }} />
          </Card>
        </Col>
      </Row>
      <ProTable<SITTestRecord>
        columns={columns}
        dataSource={demoTests}
        rowKey="id"
        search={{ labelWidth: 'auto' }}
        scroll={{ x: 1000 }}
        pagination={false}
      />
    </PageContainer>
  );
};

export default SIT;
