import React, { useEffect, useState } from 'react';
import { Row, Col, Card, Statistic, Spin } from 'antd';
import { AlertOutlined, WarningOutlined, CloseCircleOutlined } from '@ant-design/icons';
import ReactEChartsCore from 'echarts-for-react';
import { fetchStats } from '../services/api';

const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats()
      .then(setStats)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spin size="large" style={{ display: 'block', marginTop: 100 }} />;

  const events = stats?.events || [];

  // 按小时统计趋势
  const hourMap: Record<string, number> = {};
  events.forEach((e: any) => {
    const hour = e.last_triggered_at?.slice(0, 13) || '未知';
    hourMap[hour] = (hourMap[hour] || 0) + 1;
  });

  const trendOption = {
    xAxis: { type: 'category', data: Object.keys(hourMap).sort() },
    yAxis: { type: 'value' },
    series: [{ data: Object.values(hourMap), type: 'line', smooth: true, areaStyle: {} }],
    tooltip: { trigger: 'axis' },
  };

  const pieOption = {
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: [
        { value: stats?.critical || 0, name: 'Critical' },
        { value: stats?.warning || 0, name: 'Warning' },
        { value: (stats?.total || 0) - (stats?.critical || 0) - (stats?.warning || 0), name: 'Info' },
      ],
    }],
  };

  return (
    <div>
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card><Statistic title="总告警事件" value={stats?.total || 0} prefix={<AlertOutlined />} /></Card>
        </Col>
        <Col span={8}>
          <Card><Statistic title="Critical" value={stats?.critical || 0} prefix={<CloseCircleOutlined />} valueStyle={{ color: '#cf1322' }} /></Card>
        </Col>
        <Col span={8}>
          <Card><Statistic title="Warning" value={stats?.warning || 0} prefix={<WarningOutlined />} valueStyle={{ color: '#fa8c16' }} /></Card>
        </Col>
      </Row>
      <Row gutter={16}>
        <Col span={12}>
          <Card title="告警趋势"><ReactEChartsCore option={trendOption} /></Card>
        </Col>
        <Col span={12}>
          <Card title="告警分布"><ReactEChartsCore option={pieOption} /></Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;