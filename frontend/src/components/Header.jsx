import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Header.css';

const Header = () => {
    const location = useLocation();
    const navigate = useNavigate();
    const { token, logout } = useAuth();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <header className="app-header">
            <div className="container">
                <Link to="/" className="logo">InvitAI</Link>
                <nav>
                    <Link to="/" className={`nav-link ${location.pathname === '/' ? 'active' : ''}`}>首页</Link>
                    {token ? (
                        <>
                            <Link to="/create" className={`nav-link ${location.pathname === '/create' ? 'active' : ''}`}>创建请帖</Link>
                            <Link to="/history" className={`nav-link ${location.pathname === '/history' ? 'active' : ''}`}>我的邀请函</Link>
                            <button onClick={handleLogout} className="nav-link logout-btn">退出</button>
                        </>
                    ) : (
                        <Link to="/login" className={`nav-link ${location.pathname === '/login' ? 'active' : ''}`}>登录</Link>
                    )}
                </nav>
            </div>
        </header>
    );
};

export default Header;
