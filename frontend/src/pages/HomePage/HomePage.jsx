import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { listInvitations } from '../../services/api';
import './HomePage.css';

const HomePage = () => {
    const [historyList, setHistoryList] = useState([]);

    useEffect(() => {
        listInvitations().then(setHistoryList).catch(console.error);
    }, []);

    return (
        <div className="home-container">
            <section className="hero-section">
                <h1 className="hero-title">AI 生成你的专属<br />电子请帖</h1>
                <p className="hero-subtitle">
                    上传照片，选择风格，AI 自动生成唯美浪漫的网页版请帖。<br />
                    让每一份邀请都充满心意。
                </p>
                <div className="hero-actions">
                    <Link to="/create" className="cta-button">✨ 开始免费创建</Link>
                </div>
            </section>

            {historyList.length > 0 && (
                <section className="history-section">
                    <h2>🕒 最近生成的请帖</h2>
                    <div className="history-grid">
                        {historyList.map(item => (
                            <Link key={item.id} to={`/preview/${item.id}`} className="history-card">
                                <span className="card-icon">📄</span>
                                <div className="card-info">
                                    <div className="card-title">邀请函 #{item.id.substring(0, 6)}</div>
                                    <div className="card-date">
                                        {new Date(item.created_at * 1000).toLocaleString()}
                                    </div>
                                </div>
                                <span className="card-arrow">→</span>
                            </Link>
                        ))}
                    </div>
                </section>
            )}

            <section className="features-section">
                <div className="feature-card">
                    <div className="icon">✨</div>
                    <h3>AI 智能生成</h3>
                    <p>只需上传照片，AI 自动排版并生成精美网页。</p>
                </div>
                <div className="feature-card">
                    <div className="icon">🌸</div>
                    <h3>浪漫动画效果</h3>
                    <p>花瓣飘落、粒子特效，营造梦幻氛围。</p>
                </div>
                <div className="feature-card">
                    <div className="icon">🎵</div>
                    <h3>专属背景音乐</h3>
                    <p>搭配动人旋律，让感动在指尖流淌。</p>
                </div>
            </section>

            <section className="examples-section">
                <h2>精美风格预览</h2>
                <div className="examples-grid">
                    <div className="example-card" style={{ background: 'linear-gradient(135deg, #C9363E, #7A1B20)' }}>中式古典</div>
                    <div className="example-card" style={{ background: 'linear-gradient(135deg, #E8B4B8, #D4AF37)' }}>浪漫花园</div>
                    <div className="example-card" style={{ background: 'linear-gradient(135deg, #1B1464, #0a0a2e)' }}>星空之夜</div>
                </div>
            </section>

            <footer className="footer">
                <p>© 2026 InvitAI — Crafted with ❤️</p>
            </footer>
        </div>
    );
};

export default HomePage;
