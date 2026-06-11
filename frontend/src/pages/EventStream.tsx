import React, { useEffect, useState, useCallback } from 'react';
import { List, Spin, message } from 'antd';
import EventCard from '../components/EventCard';
import { fetchEvents } from '../services/api';
import { useWebSocket } from '../hooks/useWebSocket';

const EventStream: React.FC = () => {
  const [events, setEvents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const loadEvents = useCallback(() => {
    fetchEvents({ limit: 50 }).then(res => {
      setEvents(res.data.events || []);
    }).finally(() => setLoading(false));
  }, []);

  useEffect(() => { loadEvents(); }, [loadEvents]);

  useWebSocket(useCallback((data) => {
    if (data.type === 'analysis_complete') {
      message.success(`事件 #${data.event_id} AI分析完成`);
      loadEvents();
    }
  }, [loadEvents]));

  if (loading) return <Spin size="large" style={{ display: 'block', marginTop: 100 }} />;

  return (
    <div>
      <h2>实时告警事件流</h2>
      <List
        dataSource={events}
        renderItem={(event: any) => <EventCard key={event.id} event={event} />}
      />
    </div>
  );
};

export default EventStream;