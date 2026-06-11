import React, { useEffect, useState } from 'react';
import { Table, Tag, Modal, Button, Typography, Spin, message } from 'antd';
import { fetchReports, fetchReportDetail } from '../services/api';
import dayjs from 'dayjs';

const { Paragraph } = Typography;

const ReportHistory: React.FC = () => {
  const [reports, setReports] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [detailVisible, setDetailVisible] = useState(false);
  const [selectedReport, setSelectedReport] = useState<any>(null);
  const [detailLoading, setDetailLoading] = useState(false);

  const loadReports = async () => {
    setLoading(true);
    try {
      const res = await fetchReports();
      setReports(res.data.reports || []);
    } catch (e: any) {
      message.error('加载报告列表失败: ' + (e.message || '网络错误'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadReports(); }, []);

  const showDetail = async (id: number) => {
    setDetailLoading(true);
    setDetailVisible(true);
    try {
      const res = await fetchReportDetail(id);
      setSelectedReport(res.data);
    } catch (e: any) {
      message.error('加载报告详情失败: ' + (e.message || '网络错误'));
      setDetailVisible(false);
    } finally {
      setDetailLoading(false);
    }
  };

  const columns = [
    {
      title: '报告类型',
      dataIndex: 'report_type',
      key: 'report_type',
      render: (type: string) => (
        <Tag color={type === 'daily' ? 'blue' : 'purple'}>
          {type === 'daily' ? '日报' : '周报'}
        </Tag>
      )
    },
    { title: '标题', dataIndex: 'title', key: 'title', ellipsis: true },
    {
      title: '生成时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (t: string) => dayjs(t).format('YYYY-MM-DD HH:mm')
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: any) => (
        <Button type="link" onClick={() => showDetail(record.id)}>查看</Button>
      )
    }
  ];

  return (
    <div>
      <h2>报告历史</h2>
      <Table dataSource={reports} columns={columns} rowKey="id" loading={loading} />
      <Modal
        title={selectedReport?.title || '报告详情'}
        open={detailVisible}
        onCancel={() => setDetailVisible(false)}
        footer={null}
        width={800}
      >
        {detailLoading ? (
          <div style={{ textAlign: 'center', padding: 50 }}><Spin tip="加载中..." /></div>
        ) : (
          <pre style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-word', background: '#f5f5f5', padding: 16, borderRadius: 4 }}>
            {selectedReport?.content || '暂无内容'}
          </pre>
        )}
      </Modal>
    </div>
  );
};

export default ReportHistory;