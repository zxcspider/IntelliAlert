import React, { useEffect, useState } from 'react';
import { Table, Tag } from 'antd';
import { fetchAuditLogs } from '../services/api';

const AuditLogs: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAuditLogs().then(res => {
      setLogs(res.data.logs || []);
    }).finally(() => setLoading(false));
  }, []);

  const columns = [
    { title: '时间', dataIndex: 'created_at', key: 'created_at', render: (t: string) => new Date(t).toLocaleString() },
    { title: '用户', dataIndex: 'username', key: 'username' },
    { title: '操作类型', dataIndex: 'action', key: 'action', render: (a: string) => <Tag>{a}</Tag> },
    { title: '对象类型', dataIndex: 'resource_type', key: 'resource_type' },
    { title: '对象ID', dataIndex: 'resource_id', key: 'resource_id' },
    { title: '详情', dataIndex: 'detail', key: 'detail', ellipsis: true },
  ];

  return (
    <div>
      <h2>审计日志</h2>
      <Table dataSource={logs} columns={columns} rowKey="id" loading={loading} />
    </div>
  );
};

export default AuditLogs;