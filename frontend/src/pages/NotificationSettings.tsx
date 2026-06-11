import React, { useEffect, useState } from 'react';
import { Card, Form, Input, Switch, Button, message, Spin, Select } from 'antd';
import { fetchNotificationConfig, updateNotificationConfig } from '../services/api';

const NotificationSettings: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    fetchNotificationConfig()
      .then(res => {
        form.setFieldsValue({
          webhook_url: res.data.webhook_url,
          enabled: res.data.enabled,
          severity_filter: res.data.severity_filter || 'critical,warning',
        });
      })
      .catch(() => message.error('加载配置失败'))
      .finally(() => setLoading(false));
  }, [form]);

  const handleSave = async (values: any) => {
    setSaving(true);
    try {
      await updateNotificationConfig(values);
      message.success('配置已保存');
    } catch {
      message.error('保存失败');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <Spin size="large" style={{ display: 'block', marginTop: 100 }} />;

  return (
    <Card title="通知配置 - 钉钉机器人" style={{ maxWidth: 600 }}>
      <Form
        form={form}
        layout="vertical"
        onFinish={handleSave}
        initialValues={{ enabled: false, severity_filter: 'critical,warning' }}
      >
        <Form.Item label="启用推送" name="enabled" valuePropName="checked">
          <Switch />
        </Form.Item>

        <Form.Item
          label="Webhook URL"
          name="webhook_url"
          rules={[{ required: true, message: '请输入钉钉机器人 Webhook 地址' }]}
        >
          <Input placeholder="https://oapi.dingtalk.com/robot/send?access_token=xxx" />
        </Form.Item>

        <Form.Item label="推送级别" name="severity_filter">
          <Select mode="tags" placeholder="选择级别，为空则全部推送">
            <Select.Option value="critical">Critical</Select.Option>
            <Select.Option value="warning">Warning</Select.Option>
            <Select.Option value="info">Info</Select.Option>
          </Select>
        </Form.Item>

        <Form.Item>
          <Button type="primary" htmlType="submit" loading={saving}>
            保存配置
          </Button>
        </Form.Item>
      </Form>
    </Card>
  );
};

export default NotificationSettings;