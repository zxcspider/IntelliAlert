import React, { useEffect, useState } from 'react';
import { Table, Button, Space, Modal, Form, Input, Switch, DatePicker, Tag, message } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { fetchSilenceRules, createSilenceRule, updateSilenceRule, deleteSilenceRule } from '../services/api';
import dayjs from 'dayjs';

const SilenceRules: React.FC = () => {
  const [rules, setRules] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingRule, setEditingRule] = useState<any>(null);
  const [form] = Form.useForm();

  const loadRules = () => {
    fetchSilenceRules().then(res => {
      setRules(res.data.rules || []);
    }).finally(() => setLoading(false));
  };

  useEffect(() => { loadRules(); }, []);

  const handleSave = async (values: any) => {
    const matchersObj = parseMatchers(values.matchers);
    const data = {
      name: values.name,
      description: values.description || '',
      matchers: matchersObj,
      starts_at: values.time_range[0].toISOString(),
      ends_at: values.time_range[1].toISOString(),
      enabled: values.enabled,
    };

    if (editingRule) {
      await updateSilenceRule(editingRule.id, data);
    } else {
      await createSilenceRule(data);
    }
    message.success(editingRule ? '规则已更新' : '规则已创建');
    setModalVisible(false);
    loadRules();
  };

  const parseMatchers = (matchersStr: string) => {
    const obj: Record<string, string> = {};
    matchersStr.split(',').forEach((item: string) => {
      const [key, value] = item.split(':').map(s => s.trim());
      if (key && value) obj[key] = value;
    });
    return obj;
  };

  const columns = [
    { title: '名称', dataIndex: 'name', key: 'name' },
    { title: '描述', dataIndex: 'description', key: 'description' },
    { title: '匹配条件', dataIndex: 'matchers', key: 'matchers', render: (m: any) => JSON.stringify(m) },
    { title: '开始时间', dataIndex: 'starts_at', key: 'starts_at', render: (t: string) => dayjs(t).format('YYYY-MM-DD HH:mm') },
    { title: '结束时间', dataIndex: 'ends_at', key: 'ends_at', render: (t: string) => dayjs(t).format('YYYY-MM-DD HH:mm') },
    {
      title: '启用', dataIndex: 'enabled', key: 'enabled', render: (v: boolean) => <Tag color={v ? 'green' : 'red'}>{v ? '是' : '否'}</Tag>
    },
    {
      title: '操作', key: 'action', render: (_: any, record: any) => (
        <Space>
          <Button icon={<EditOutlined />} size="small" onClick={() => { setEditingRule(record); form.setFieldsValue({
            name: record.name,
            description: record.description,
            matchers: Object.entries(record.matchers).map(([k,v]) => `${k}:${v}`).join(','),
            time_range: [dayjs(record.starts_at), dayjs(record.ends_at)],
            enabled: record.enabled,
          }); setModalVisible(true); }}>编辑</Button>
          <Button icon={<DeleteOutlined />} size="small" danger onClick={() => {
            deleteSilenceRule(record.id).then(() => { message.success('已删除'); loadRules(); });
          }}>删除</Button>
        </Space>
      )
    }
  ];

  return (
    <div>
      <Space style={{ marginBottom: 16 }}>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => { setEditingRule(null); form.resetFields(); setModalVisible(true); }}>
          新建规则
        </Button>
      </Space>
      <Table dataSource={rules} columns={columns} rowKey="id" loading={loading} />
      <Modal
        title={editingRule ? '编辑静默规则' : '新建静默规则'}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        onOk={() => form.submit()}
      >
        <Form form={form} layout="vertical" onFinish={handleSave} initialValues={{ enabled: true }}>
          <Form.Item name="name" label="规则名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea />
          </Form.Item>
          <Form.Item name="matchers" label="匹配条件" rules={[{ required: true }]} help="格式: key:value, 多个用逗号分隔，例如 hostname:prod-01,severity:critical">
            <Input placeholder="hostname:prod-server-01" />
          </Form.Item>
          <Form.Item name="time_range" label="静默时间范围" rules={[{ required: true }]}>
            <DatePicker.RangePicker showTime format="YYYY-MM-DD HH:mm" style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="enabled" label="启用" valuePropName="checked">
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default SilenceRules;