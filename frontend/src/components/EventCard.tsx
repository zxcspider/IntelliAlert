import React from 'react';
import { Card, Tag, Space, Typography } from 'antd';
import { AlertOutlined, ClockCircleOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';

const { Text, Paragraph } = Typography;

const severityColor: Record<string, string> = {
  critical: 'red',
  warning: 'orange',
  info: 'blue',
};

// ========== 新增：状态映射 ==========
const statusMap: Record<string, { color: string; text: string }> = {
  active: { color: 'red', text: '活跃' },
  acknowledged: { color: 'blue', text: '已确认' },
  resolved: { color: 'green', text: '已解决' },
};

interface EventCardProps {
  event: {
    id: number;
    name: string;
    severity: string;
    status: string;
    alert_count: number;
    description: string;
    ai_analysis_status: string;
    last_triggered_at: string;
  };
}

const EventCard: React.FC<EventCardProps> = ({ event }) => {
  const navigate = useNavigate();

  return (
    <Card
      hoverable
      style={{ marginBottom: 12 }}
      onClick={() => navigate(`/events/${event.id}`)}
    >
      <Space direction="vertical" style={{ width: '100%' }}>
        <Space>
          <AlertOutlined style={{ color: severityColor[event.severity] || 'gray' }} />
          <Text strong>{event.name}</Text>
          <Tag color={severityColor[event.severity]}>{event.severity}</Tag>
          {/* ========== 修改：状态标签使用映射 ========== */}
          <Tag color={statusMap[event.status]?.color || 'default'}>
            {statusMap[event.status]?.text || event.status}
          </Tag>
          <Tag color={event.ai_analysis_status === 'completed' ? 'green' : 'processing'}>
            {event.ai_analysis_status}
          </Tag>
        </Space>
        <Paragraph ellipsis={{ rows: 2 }} type="secondary" style={{ marginBottom: 0 }}>
          {event.description}
        </Paragraph>
        <Space>
          <ClockCircleOutlined />
          <Text type="secondary">{event.last_triggered_at}</Text>
          <Text type="secondary">告警次数: {event.alert_count}</Text>
        </Space>
      </Space>
    </Card>
  );
};

export default EventCard;