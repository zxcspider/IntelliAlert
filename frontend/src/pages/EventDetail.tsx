import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Descriptions, Tag, Spin, Button, Space, Divider, Typography, message } from 'antd';
import { ArrowLeftOutlined } from '@ant-design/icons';
import { fetchEventDetail, fetchEventAnalysis, submitFeedback, acknowledgeEvent, resolveEvent } from '../services/api';

const { Paragraph, Title } = Typography;

const statusMap: Record<string, { color: string; text: string }> = {
  active: { color: 'red', text: '活跃' },
  acknowledged: { color: 'blue', text: '已确认' },
  resolved: { color: 'green', text: '已解决' },
};

const EventDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [event, setEvent] = useState<any>(null);
  const [analysis, setAnalysis] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  const loadEvent = async () => {
    const { data } = await fetchEventDetail(Number(id));
    setEvent(data);
  };

  useEffect(() => {
    Promise.all([
      fetchEventDetail(Number(id)),
      fetchEventAnalysis(Number(id)).catch(() => null),
    ]).then(([eventRes, analysisRes]) => {
      setEvent(eventRes.data);
      setAnalysis(analysisRes?.data || null);
    }).finally(() => setLoading(false));
  }, [id]);

  if (loading) return <Spin size="large" style={{ display: 'block', marginTop: 100 }} />;
  if (!event) return <div>事件不存在</div>;

  return (
    <div>
      <Button icon={<ArrowLeftOutlined />} onClick={() => navigate(-1)} style={{ marginBottom: 16 }}>返回</Button>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        {/* 左侧：事件信息 */}
        <Card title="告警事件详情">
          <Descriptions column={1} bordered size="small">
            <Descriptions.Item label="名称">{event.name}</Descriptions.Item>
            <Descriptions.Item label="级别">
              <Tag color={event.severity === 'critical' ? 'red' : 'orange'}>{event.severity}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="状态">
              <Tag color={statusMap[event.status]?.color || 'default'}>
                {statusMap[event.status]?.text || event.status}
              </Tag>
            </Descriptions.Item>
            <Descriptions.Item label="告警次数">{event.alert_count}</Descriptions.Item>
            <Descriptions.Item label="来源">{event.source}</Descriptions.Item>
            <Descriptions.Item label="触发时间">{event.first_triggered_at}</Descriptions.Item>
            <Descriptions.Item label="最后触发">{event.last_triggered_at}</Descriptions.Item>
          </Descriptions>
          <Divider />
          <Title level={5}>描述</Title>
          <Paragraph>{event.description}</Paragraph>
          {event.labels && (
            <>
              <Title level={5}>标签</Title>
              {Object.entries(event.labels).map(([k, v]) => (
                <Tag key={k}>{k}: {v as string}</Tag>
              ))}
            </>
          )}
        </Card>

        {/* 右侧：AI 分析 */}
        <Card title="AI 分析结果">
          {analysis ? (
            <>
              <Descriptions column={1} bordered size="small">
                <Descriptions.Item label="是否真实告警">
                  <Tag color={analysis.is_real_alert ? 'red' : 'green'}>
                    {analysis.is_real_alert ? '真实故障' : '疑似误报'}
                  </Tag>
                </Descriptions.Item>
                <Descriptions.Item label="模型">{analysis.model_used}</Descriptions.Item>
                <Descriptions.Item label="Token 消耗">{analysis.tokens_used}</Descriptions.Item>
              </Descriptions>
              <Divider />
              <Title level={5}>📋 总结</Title>
              <Paragraph>{analysis.summary}</Paragraph>
              <Title level={5}>🔍 根因分析</Title>
              <Paragraph>{analysis.root_cause}</Paragraph>
              <Title level={5}>💡 处理建议</Title>
              <Paragraph style={{ whiteSpace: 'pre-wrap' }}>{analysis.suggestion}</Paragraph>
              <Divider />
              <Space>
                <Button type="primary" onClick={() => submitFeedback(Number(id), true, '分析有帮助').then(() => alert('感谢反馈！'))}>
                  👍 有用
                </Button>
                <Button onClick={() => submitFeedback(Number(id), false, '分析不够准确').then(() => alert('感谢反馈！'))}>
                  👎 不太准
                </Button>
              </Space>
            </>
          ) : (
            <Paragraph type="secondary">AI 分析结果尚未生成或查询失败</Paragraph>
          )}

          {/* ========== 新增：告警操作区 ========== */}
          <Divider />
          <Title level={5}>⚡ 操作</Title>
          <Space>
            {event.status !== 'acknowledged' && event.status !== 'resolved' && (
              <Button
                type="primary"
                ghost
                onClick={async () => {
                  await acknowledgeEvent(event.id, 'admin');
                  message.success('已确认告警');
                  loadEvent();
                }}
              >
                ✅ 确认告警
              </Button>
            )}
            {event.status !== 'resolved' && (
              <Button
                type="primary"
                danger
                onClick={async () => {
                  await resolveEvent(event.id, 'admin');
                  message.success('已解决告警');
                  loadEvent();
                }}
              >
                ✔️ 标记已解决
              </Button>
            )}
          </Space>
          {event.acknowledged_at && (
            <Paragraph style={{ marginTop: 8, color: '#1890ff' }}>
              确认人：{event.acknowledged_by} 时间：{event.acknowledged_at}
            </Paragraph>
          )}
          {event.resolved_at && (
            <Paragraph style={{ color: '#52c41a' }}>
              解决人：{event.resolved_by} 时间：{event.resolved_at}
            </Paragraph>
          )}
        </Card>
      </div>
    </div>
  );
};

export default EventDetail;