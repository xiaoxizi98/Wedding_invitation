import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useGeneration } from '../../hooks/useGeneration';
import { getInvitationMeta, toggleFavorite } from '../../services/api';
import './PreviewPage.css';

const PreviewPage = () => {
    const { taskId } = useParams();
    const { status, progress, message, invitationUrl, error, trackTask } = useGeneration();
    const [localStatus, setLocalStatus] = useState('generating'); // generating | done
    const [meta, setMeta] = useState(null);
    const [isMobileView, setIsMobileView] = useState(false);
    const [isFavorite, setIsFavorite] = useState(false);

    useEffect(() => {
        if (!taskId) return;

        // Try to fetch existing meta first
        getInvitationMeta(taskId)
            .then(data => {
                setMeta(data);
                setIsFavorite(data.is_favorite);
                setLocalStatus('done');
            })
            .catch(() => {
                // If not found or error, assume it's a new task and track it
                setLocalStatus('generating');
                trackTask(taskId);
            });
    }, [taskId]);

    // Update local state when generation finishes
    useEffect(() => {
        if (status === 'done' && invitationUrl) {
            setLocalStatus('done');
        }
    }, [status, invitationUrl]);

    const handleCopy = () => {
        const url = meta?.invitation_url || invitationUrl;
        if (url) {
            navigator.clipboard.writeText(url);
            alert("链接已复制！");
        }
    };

    const handleToggleFavorite = async () => {
        try {
            const result = await toggleFavorite(taskId);
            setIsFavorite(result.is_favorite);
        } catch (err) {
            alert(err.message);
        }
    };

    // Show error if generation failed
    if (status === 'error' || error) {
        return (
            <div className="preview-container generating">
                <h2 style={{ color: '#ff4d4f' }}>生成失败</h2>
                <p className="tips">{error}</p>
                <Link to="/create" className="action-btn" style={{ marginTop: 20 }}>返回重试</Link>
            </div>
        );
    }

    // Show loading/generating state
    if (localStatus === 'generating' && status !== 'done') {
        return (
            <div className="preview-container generating">
                <div className="progress-circle">
                    <div className="spinner"></div>
                    <div className="percentage">{Math.round(progress)}%</div>
                </div>
                <h2 className="status-text">{message || "正在生成..."}</h2>
                <div className="progress-bar">
                    <div className="progress-fill" style={{ width: `${progress}%` }}></div>
                </div>
                <p className="tips">请耐心等待，AI 正在为您设计专属网页...</p>
            </div>
        );
    }

    // Show result
    const finalUrl = meta?.invitation_url || invitationUrl;
    
    return (
        <div className="preview-container done">
            <div className="preview-header">
                <h1>您的请帖已生成 ✨</h1>
                <div className="actions">
                    <button 
                        className={`action-btn fav-btn ${isFavorite ? 'active' : ''}`}
                        onClick={handleToggleFavorite}
                    >
                        {isFavorite ? '★ 已收藏' : '☆ 收藏'}
                    </button>
                    <button
                        className={`action-btn ${isMobileView ? 'active' : ''}`}
                        onClick={() => setIsMobileView(!isMobileView)}
                    >
                        📱 手机预览
                    </button>
                    <button className="action-btn primary" onClick={handleCopy}>
                        🔗 复制链接
                    </button>
                    <Link to="/create" className="action-btn">
                        🔄 重新生成
                    </Link>
                </div>
            </div>

            <div className={`iframe-container ${isMobileView ? 'mobile' : ''}`}>
                <div className="iframe-wrapper">
                    <iframe src={finalUrl} title="Invitation Preview" />
                </div>
            </div>
        </div>
    );
};

export default PreviewPage;
