import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { listInvitations, toggleFavorite } from '../../services/api';
import './HistoryPage.css';

export default function HistoryPage() {
  const [invitations, setInvitations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const data = await listInvitations();
      setInvitations(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleToggleFavorite = async (id) => {
    try {
      const updated = await toggleFavorite(id);
      setInvitations(invs => invs.map(inv => 
        inv.id === id ? { ...inv, is_favorite: updated.is_favorite } : inv
      ));
    } catch (err) {
      alert(err.message);
    }
  };

  if (loading) return <div className="history-container">Loading...</div>;
  if (error) return <div className="history-container error">{error}</div>;

  return (
    <div className="history-container">
      <h2>我的邀请函</h2>
      {invitations.length === 0 ? (
        <div className="empty-state">
          <p>暂无生成记录</p>
          <Link to="/create" className="primary-btn">去生成</Link>
        </div>
      ) : (
        <div className="invitation-grid">
          {invitations.map(inv => (
            <div key={inv.id} className="invitation-card">
              <div className="card-header">
                <span className="date">{new Date(inv.created_at).toLocaleString()}</span>
                <button 
                  className={`fav-btn ${inv.is_favorite ? 'active' : ''}`}
                  onClick={() => handleToggleFavorite(inv.id)}
                >
                  {inv.is_favorite ? '★ 已收藏' : '☆ 收藏'}
                </button>
              </div>
              <div className="card-body">
                <p>ID: {inv.id}</p>
                <div className="actions">
                  <Link to={`/preview/${inv.id}`} className="view-btn">查看 / 编辑</Link>
                  <a href={inv.url} target="_blank" rel="noopener noreferrer" className="link-btn">直接访问</a>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
