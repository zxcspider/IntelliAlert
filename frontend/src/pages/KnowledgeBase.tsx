import React, { useEffect, useState } from 'react';
import { Table, Tag, Input, Button, Drawer, Descriptions, Space, message } from 'antd';
import { SearchOutlined, EyeOutlined } from '@ant-design/icons';
import { fetchKnowledgeItems, fetchKnowledgeDetail } from '../services/api';
import dayjs from 'dayjs';

const KnowledgeBase: React.FC = () => {
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [selectedItem, setSelectedItem] = useState<any>(null);
  const [drawerVisible, setDrawerVisible] = useState(false);

  const loadData = async () => {
    setLoading(true);
    try {
      const res = await fetchKnowledgeItems({ search: search || undefined });
      setData(res.data.items || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadData(); }, []);

  const showDetail = async (id: number) => {
    try {
      const res = await fetchKnowledgeDetail(id);
      setSelectedItem(res.data);
      setDrawerVisible(true);
    } catch {
      message.error('加载详情失败');
    }
  };

  const columns = [
    { title: '告警名称', dataIndex: 'name', key: 'name', width: 180 },
    { title: '总结', dataIndex: 'summary', key: 'summary', ellipsis: true },
    {
      title: '有用次数', dataIndex: 'useful_count', key: 'useful_count', width: 100,
      render: (v: number) => <Tag color="blue">{v}</Tag>
    },
    {
      title: '收录时间', dataIndex: 'created_at', key: 'created_at', width: 180,
      render: (t: string) => dayjs(t).format('YYYY-MM-DD HH:mm')
    },
    {
      title: '操作', key: 'action', width: 80,
      render: (_: any, record: any) => (
        <Button icon={<EyeOutlined />} size="small" onClick={() => showDetail(record.id)}>详情</Button>
      )
    }
  ];

  return (
    <div>
      <h2>📚 知识库</h2>
      <Space style={{ marginBottom: 16 }}>
        <Input
          placeholder="搜索告警名称..."
          prefix={<SearchOutlined />}
          value={search}
          onChange={e => setSearch(e.target.value)}
          onPressEnter={loadData}
          style={{ width: 400 }}
        />
        <Button type="primary" onClick={loadData}>搜索</Button>
      </Space>

      <Table dataSource={data} columns={columns} rowKey="id" loading={loading} />

      <Drawer
        title="知识条目详情"
        open={drawerVisible}
        onClose={() => setDrawerVisible(false)}
        width={600}
      >
        {selectedItem && (
          <>
            <Descriptions column={1} bordered size="small">
              <Descriptions.Item label="告警名称">{selectedItem.name}</Descriptions.Item>
              <Descriptions.Item label="收录时间">{dayjs(selectedItem.created_at).format('YYYY-MM-DD HH:mm')}</Descriptions.Item>
              <Descriptions.Item label="有用次数">{selectedItem.useful_count}</Descriptions.Item>
            </Descriptions>
            <h3>📋 总结</h3>
            <p>{selectedItem.summary}</p>
            <h3>🔍 根因分析</h3>
            <p>{selectedItem.root_cause}</p>
            <h3>💡 处理建议</h3>
            <p style={{ whiteSpace: 'pre-wrap' }}>{selectedItem.suggestion}</p>
            {selectedItem.labels && (
              <>
                <h3>🏷️ 标签</h3>
                {Object.entries(selectedItem.labels).map(([k, v]) => (
                  <Tag key={k}>{k}: {v as string}</Tag>
                ))}
              </>
            )}
          </>
        )}
      </Drawer>
    </div>
  );
};

export default KnowledgeBase;