import { PageContainer } from '@ant-design/pro-components';
import { ProTable } from '@ant-design/pro-components';
import type { ProColumns } from '@ant-design/pro-components';
import { Tag, Button, message, Alert } from 'antd';
import { DownloadOutlined, UploadOutlined, ReloadOutlined } from '@ant-design/icons';
import { useTranslation } from 'react-i18next';

interface MaterialRecord {
  id: string;
  category: string;
  description: string;
  spec: string;
  supplier: string;
  standardLT: number;
  orderDate: string;
  eta: string;
  actualDate: string;
  status: string;
  remarks: string;
}

const Materials: React.FC = () => {
  const { t } = useTranslation();

  // Sample template data for demonstration
  const demoMaterials: MaterialRecord[] = [
    { id: '1', category: 'LCD', description: '15.6" FHD IPS', spec: 'LP156WFC-SPK1', supplier: 'BOE', standardLT: 18, orderDate: '2026-06-15', eta: '2026-10-18', actualDate: '', status: t('materials.statusProducing'), remarks: '' },
    { id: '2', category: 'LCD', description: '14" 2.8K OLED', spec: 'LP140WU1-SPB1', supplier: 'Samsung', standardLT: 18, orderDate: '2026-06-15', eta: '2026-10-18', actualDate: '', status: t('materials.statusDelayed'), remarks: '' },
    { id: '3', category: 'Tooling', description: 'A-cover Mold T0-T5', spec: 'Custom', supplier: 'Mold Factory A', standardLT: 18, orderDate: '2026-06-29', eta: '2026-09-20', actualDate: '2026-09-18', status: t('materials.statusArrived'), remarks: '' },
    { id: '4', category: 'Tooling', description: 'D-cover Mold T0-T5', spec: 'Custom', supplier: 'Mold Factory A', standardLT: 18, orderDate: '2026-06-29', eta: '2026-09-20', actualDate: '', status: t('materials.statusShipped'), remarks: '' },
    { id: '5', category: 'IC', description: 'Main Controller', spec: 'Custom SKU', supplier: 'IC Supplier', standardLT: 16, orderDate: '2026-07-01', eta: '2026-10-17', actualDate: '', status: t('materials.statusProducing'), remarks: '' },
    { id: '6', category: 'Chassis', description: 'CNC Aluminum A-cover', spec: 'Custom', supplier: 'CNC Factory', standardLT: 10, orderDate: '2026-08-04', eta: '2026-10-12', actualDate: '', status: t('materials.statusProducing'), remarks: '' },
    { id: '7', category: 'Hinge', description: '360° Hinge', spec: 'Custom SKU', supplier: 'Hinge Factory', standardLT: 12, orderDate: '2026-07-15', eta: '2026-10-06', actualDate: '2026-10-03', status: t('materials.statusArrived'), remarks: '' },
    { id: '8', category: 'Keyboard', description: 'Backlit Keyboard', spec: 'Custom SKU', supplier: 'KB Factory', standardLT: 10, orderDate: '2026-07-20', eta: '2026-09-28', actualDate: '2026-09-25', status: t('materials.statusArrived'), remarks: '' },
    { id: '9', category: 'Battery', description: '72Wh Li-ion Pack', spec: 'Custom SKU', supplier: 'Battery Factory', standardLT: 10, orderDate: '2026-08-01', eta: '2026-10-10', actualDate: '', status: t('materials.statusShipped'), remarks: '' },
    { id: '10', category: 'Thermal', description: 'Dual Fan + Heatpipe', spec: 'Custom SKU', supplier: 'Thermal Factory', standardLT: 8, orderDate: '2026-08-10', eta: '2026-10-05', actualDate: '2026-10-02', status: t('materials.statusArrived'), remarks: '' },
    { id: '11', category: 'PCB', description: 'Main Board PCB', spec: 'Custom SKU', supplier: 'PCB Factory', standardLT: 4, orderDate: '2026-09-01', eta: '2026-09-28', actualDate: '2026-09-26', status: t('materials.statusArrived'), remarks: '' },
    { id: '12', category: 'Package', description: 'Color Box + Manual', spec: 'Custom', supplier: 'Package Factory', standardLT: 4, orderDate: '', eta: '', actualDate: '', status: t('materials.statusPending'), remarks: '' },
  ];

  const delayedCount = demoMaterials.filter((m) => m.status === t('materials.statusDelayed')).length;

  const columns: ProColumns<MaterialRecord>[] = [
    { title: 'No.', dataIndex: 'id', width: 50, search: false },
    { title: t('materials.category'), dataIndex: 'category', width: 100 },
    { title: t('materials.description'), dataIndex: 'description', width: 160, search: false },
    { title: t('materials.spec'), dataIndex: 'spec', width: 140, search: false },
    { title: t('materials.supplier'), dataIndex: 'supplier', width: 120 },
    {
      title: t('materials.ltWeeks'), dataIndex: 'standardLT', width: 90, search: false,
      render: (_, record) => `${record.standardLT}w`,
    },
    { title: t('materials.orderDate'), dataIndex: 'orderDate', width: 110, search: false, valueType: 'date' },
    { title: t('materials.eta'), dataIndex: 'eta', width: 110, search: false, valueType: 'date' },
    { title: t('materials.actual'), dataIndex: 'actualDate', width: 110, search: false, valueType: 'date' },
    {
      title: t('materials.status'), dataIndex: 'status', width: 100, valueType: 'select',
      valueEnum: {
        [t('materials.statusPending')]: { text: t('materials.statusPending'), status: 'Default' },
        [t('materials.statusOrdered')]: { text: t('materials.statusOrdered'), status: 'Processing' },
        [t('materials.statusProducing')]: { text: t('materials.statusProducing'), status: 'Processing' },
        [t('materials.statusShipped')]: { text: t('materials.statusShipped'), status: 'Default' },
        [t('materials.statusArrived')]: { text: t('materials.statusArrived'), status: 'Success' },
        [t('materials.statusDelayed')]: { text: t('materials.statusDelayed'), status: 'Error' },
        [t('materials.statusCancelled')]: { text: t('materials.statusCancelled'), status: 'Warning' },
      },
      render: (_, record) => {
        const colorMap: Record<string, string> = {
          [t('materials.statusPending')]: 'default',
          [t('materials.statusOrdered')]: 'processing',
          [t('materials.statusProducing')]: 'processing',
          [t('materials.statusShipped')]: 'blue',
          [t('materials.statusArrived')]: 'success',
          [t('materials.statusDelayed')]: 'error',
          [t('materials.statusCancelled')]: 'warning',
        };
        return <Tag color={colorMap[record.status] ?? 'default'}>{record.status}</Tag>;
      },
    },
    { title: t('materials.remarks'), dataIndex: 'remarks', width: 120, search: false, ellipsis: true },
  ];

  return (
    <PageContainer
      title={t('materials.title')}
      extra={[
        <Button key="upload" icon={<UploadOutlined />} onClick={() => message.info(t('common.comingSoon'))}>{t('common.import')}</Button>,
        <Button key="export" icon={<DownloadOutlined />} onClick={() => message.info(t('common.comingSoon'))}>{t('common.export')}</Button>,
      ]}
    >
      <Alert
        message={t('common.demoNotice')}
        description={t('common.sampleData')}
        type="info"
        showIcon
        style={{ marginBottom: 16 }}
      />
      <ProTable<MaterialRecord>
        columns={columns}
        dataSource={demoMaterials}
        rowKey="id"
        search={{ labelWidth: 'auto' }}
        scroll={{ x: 1400 }}
        pagination={false}
        rowSelection={{}}
        headerTitle={`${delayedCount} ${t('materials.delayed')}`}
        toolBarRender={() => [
          <Button key="refresh" icon={<ReloadOutlined />} onClick={() => message.info(t('common.comingSoon'))}>
            {t('common.refresh')}
          </Button>,
        ]}
      />
    </PageContainer>
  );
};

export default Materials;
