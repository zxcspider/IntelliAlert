import React, { useEffect, useRef, useState } from 'react';
import { Graph } from '@antv/g6';
import { Card, Drawer, Descriptions, Tag, Spin, Typography } from 'antd';
import { fetchTopology } from '../services/api';

const { Text } = Typography;

const Topology: React.FC = () => {
  const containerRef = useRef<HTMLDivElement>(null);
  const graphRef = useRef<Graph | null>(null);
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const [drawerVisible, setDrawerVisible] = useState(false);
  const [loading, setLoading] = useState(true);

  const initGraph = async () => {
    const res = await fetchTopology();
    const data = res.data;

    const nodes = data.nodes.map((n: any) => ({
      id: n.id,
      data: {
        label: n.label,
        status: n.status,
        alertCount: n.alert_count,
        hostname: n.hostname,
        type: n.type,
      },
    }));

    const edges = data.edges.map((e: any) => ({
      source: e.source,
      target: e.target,
      data: { label: e.label },
    }));

    if (!containerRef.current) return;

    if (graphRef.current) {
      graphRef.current.destroy();
    }

    const graph = new Graph({
      container: containerRef.current,
      width: containerRef.current.clientWidth,
      height: containerRef.current.clientHeight || 600,
      autoFit: 'view',
      background: '#0a0f1a',
      node: {
        type: 'circle',
        style: (d: any) => {
          const status = d.data?.status;
          let baseColor = 'rgba(0, 200, 255, 0.6)';
          let shadowColor = 'rgba(0, 255, 255, 0.4)';
          let animation = '';
          if (status === 'critical') {
            baseColor = 'rgba(255, 77, 79, 0.8)';
            shadowColor = 'rgba(255, 0, 0, 0.6)';
            animation = 'pulse-critical 1.5s infinite';
          } else if (status === 'warning') {
            baseColor = 'rgba(250, 140, 22, 0.8)';
            shadowColor = 'rgba(255, 165, 0, 0.6)';
            animation = 'pulse-warning 1.5s infinite';
          } else if (status === 'info') {
            baseColor = 'rgba(24, 144, 255, 0.8)';
          }
          return {
            size: 60,
            fill: baseColor,
            stroke: shadowColor,
            lineWidth: 3,
            shadowBlur: 20,
            shadowColor: shadowColor,
            animation: animation,
          };
        },
      },
      edge: {
        style: {
          stroke: '#00ffff33',
          lineWidth: 2,
          lineDash: [4, 4],
          endArrow: true,
        },
      },
      behaviors: ['drag-canvas', 'zoom-canvas', 'drag-element'],
      layout: {
        type: 'force',
        linkDistance: 200,
        preventOverlap: true,
      },
      data: { nodes, edges },
      plugins: [
        {
          type: 'node-label',
          key: 'node-label',
          style: {
            fill: '#fff',
            fontSize: 12,
            textShadowColor: '#000',
            textShadowBlur: 2,
            offsetY: 15,
          },
        },
      ],
    });

    graph.render();

    graph.on('node:click', (evt: any) => {
      const nodeId = evt.target?.id;
      const model = data.nodes.find((n: any) => n.id === nodeId);
      if (model) {
        setSelectedNode(model);
        setDrawerVisible(true);
      }
    });

    graphRef.current = graph;
    setLoading(false);
  };

  useEffect(() => {
    initGraph();
    const timer = setInterval(initGraph, 10000);
    return () => {
      clearInterval(timer);
      graphRef.current?.destroy();
    };
  }, []);

  const styleSheet = `
    @keyframes pulse-critical {
      0% { transform: scale(1); opacity: 0.8; }
      50% { transform: scale(1.1); opacity: 1; }
      100% { transform: scale(1); opacity: 0.8; }
    }
    @keyframes pulse-warning {
      0% { transform: scale(1); opacity: 0.8; }
      50% { transform: scale(1.1); opacity: 1; }
      100% { transform: scale(1); opacity: 0.8; }
    }
  `;

  return (
    <div style={{ display: 'flex', gap: 16 }}>
      <Card
        title="服务拓扑图"
        style={{ flex: 2 }}
        bodyStyle={{ padding: 0, height: 600, position: 'relative' }}
      >
        {loading && (
          <Spin size="large" style={{ position: 'absolute', top: '50%', left: '50%' }} />
        )}
        <div ref={containerRef} style={{ width: '100%', height: 600 }} />
      </Card>

      <Drawer
        title={selectedNode ? `节点详情 - ${selectedNode.label}` : '节点详情'}
        open={drawerVisible}
        onClose={() => setDrawerVisible(false)}
        width={400}
      >
        {selectedNode && (
          <Descriptions column={1} bordered size="small">
            <Descriptions.Item label="节点ID">{selectedNode.id}</Descriptions.Item>
            <Descriptions.Item label="名称">{selectedNode.label}</Descriptions.Item>
            <Descriptions.Item label="类型">{selectedNode.type}</Descriptions.Item>
            <Descriptions.Item label="主机">{selectedNode.hostname || '-'}</Descriptions.Item>
            <Descriptions.Item label="告警数量">
              <Tag color="red">{selectedNode.alert_count || 0}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="最高级别">
              <Tag color={
                selectedNode.status === 'critical' ? 'red' :
                selectedNode.status === 'warning' ? 'orange' : 'green'
              }>
                {selectedNode.status || '无'}
              </Tag>
            </Descriptions.Item>
          </Descriptions>
        )}
      </Drawer>
      <style>{styleSheet}</style>
    </div>
  );
};

export default Topology;