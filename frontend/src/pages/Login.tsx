import React, { useState, useRef, useEffect } from 'react';
import { Form, Input, Button, message } from 'antd';
import { UserOutlined, LockOutlined, ThunderboltOutlined } from '@ant-design/icons';
import { loginApi } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

const Login: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();
  const canvasRef = useRef<HTMLCanvasElement>(null);

  // 粒子动画背景
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animationId: number;
    let particles: Array<{
      x: number; y: number; vx: number; vy: number; size: number; opacity: number;
    }> = [];

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
      initParticles();
    };

    const initParticles = () => {
      const count = Math.floor((canvas.width * canvas.height) / 8000);
      particles = [];
      for (let i = 0; i < count; i++) {
        particles.push({
          x: Math.random() * canvas.width,
          y: Math.random() * canvas.height,
          vx: (Math.random() - 0.5) * 0.5,
          vy: (Math.random() - 0.5) * 0.5,
          size: Math.random() * 2 + 1,
          opacity: Math.random() * 0.5 + 0.3,
        });
      }
    };

    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      // 连线
      for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
          const dx = particles[i].x - particles[j].x;
          const dy = particles[i].y - particles[j].y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < 120) {
            ctx.strokeStyle = `rgba(0, 200, 255, ${0.15 * (1 - dist / 120)})`;
            ctx.lineWidth = 0.5;
            ctx.beginPath();
            ctx.moveTo(particles[i].x, particles[i].y);
            ctx.lineTo(particles[j].x, particles[j].y);
            ctx.stroke();
          }
        }
      }
      // 绘制粒子
      particles.forEach((p) => {
        ctx.fillStyle = `rgba(0, 220, 255, ${p.opacity})`;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fill();
        // 移动
        p.x += p.vx;
        p.y += p.vy;
        if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
        if (p.y < 0 || p.y > canvas.height) p.vy *= -1;
      });
      animationId = requestAnimationFrame(animate);
    };

    resize();
    window.addEventListener('resize', resize);
    animate();

    return () => {
      cancelAnimationFrame(animationId);
      window.removeEventListener('resize', resize);
    };
  }, []);

  const onFinish = async (values: { username: string; password: string }) => {
    setLoading(true);
    try {
      const res = await loginApi(values.username, values.password);
      login(res.data.access_token, res.data.user);
      message.success('登录成功');
      navigate('/');
    } catch (e: any) {
      message.error(e.response?.data?.detail || '登录失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <canvas ref={canvasRef} style={styles.canvas} />
      <div style={styles.cardWrapper}>
        <div style={styles.glowBorder} />
        <div style={styles.card}>
          <div style={styles.logoArea}>
            <ThunderboltOutlined style={styles.logoIcon} />
            <h1 style={styles.title}>IntelliAlert</h1>
            <p style={styles.subtitle}>智能告警平台</p>
          </div>
          <Form onFinish={onFinish} size="large" style={styles.form}>
            <Form.Item name="username" rules={[{ required: true, message: '请输入用户名' }]}>
              <Input
                prefix={<UserOutlined style={{ color: '#00d4ff' }} />}
                placeholder="用户名"
                style={styles.input}
              />
            </Form.Item>
            <Form.Item name="password" rules={[{ required: true, message: '请输入密码' }]}>
              <Input.Password
                prefix={<LockOutlined style={{ color: '#00d4ff' }} />}
                placeholder="密码"
                style={styles.input}
              />
            </Form.Item>
            <Form.Item>
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                block
                style={styles.button}
              >
                登 录
              </Button>
            </Form.Item>
          </Form>
        </div>
      </div>
    </div>
  );
};

// 科技感样式
const styles: Record<string, React.CSSProperties> = {
  container: {
    position: 'relative',
    width: '100vw',
    height: '100vh',
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    background: 'linear-gradient(135deg, #0a0f1a 0%, #0d1b2a 50%, #0a1628 100%)',
    overflow: 'hidden',
  },
  canvas: {
    position: 'absolute',
    top: 0,
    left: 0,
    width: '100%',
    height: '100%',
    zIndex: 0,
  },
  cardWrapper: {
    position: 'relative',
    zIndex: 1,
    width: 420,
    padding: 3,
    borderRadius: 12,
    background: 'linear-gradient(135deg, rgba(0,200,255,0.4), rgba(100,0,255,0.4))',
    boxShadow: '0 0 30px rgba(0,200,255,0.3), 0 0 60px rgba(100,0,255,0.2)',
  },
  glowBorder: {
    position: 'absolute',
    top: -2,
    left: -2,
    right: -2,
    bottom: -2,
    borderRadius: 12,
    background: 'linear-gradient(45deg, #00d4ff, #7000ff, #00d4ff)',
    backgroundSize: '200% 200%',
    animation: 'glow 3s ease-in-out infinite',
    zIndex: -1,
    filter: 'blur(10px)',
    opacity: 0.6,
  },
  card: {
    background: 'rgba(10, 20, 40, 0.95)',
    borderRadius: 10,
    padding: '40px 36px 30px',
    backdropFilter: 'blur(10px)',
    border: '1px solid rgba(0, 200, 255, 0.2)',
  },
  logoArea: {
    textAlign: 'center',
    marginBottom: 32,
  },
  logoIcon: {
    fontSize: 48,
    color: '#00d4ff',
    marginBottom: 8,
    textShadow: '0 0 20px rgba(0,200,255,0.8)',
  },
  title: {
    color: '#fff',
    fontSize: 28,
    fontWeight: 700,
    margin: 0,
    letterSpacing: 2,
    textShadow: '0 0 10px rgba(0,200,255,0.5)',
  },
  subtitle: {
    color: 'rgba(255,255,255,0.5)',
    fontSize: 14,
    margin: '8px 0 0',
    letterSpacing: 4,
  },
  form: {
    marginTop: 8,
  },
  input: {
    background: 'rgba(0, 20, 40, 0.8)',
    border: '1px solid rgba(0, 200, 255, 0.3)',
    borderRadius: 6,
    color: '#fff',
  },
  button: {
    height: 45,
    fontSize: 16,
    fontWeight: 600,
    borderRadius: 6,
    background: 'linear-gradient(90deg, #00d4ff, #7000ff)',
    border: 'none',
    boxShadow: '0 0 20px rgba(0,200,255,0.4)',
    transition: 'all 0.3s ease',
  },
};

// 注入 keyframes 动画
const styleSheet = document.createElement('style');
styleSheet.textContent = `
  @keyframes glow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
  }
`;
document.head.appendChild(styleSheet);

export default Login;