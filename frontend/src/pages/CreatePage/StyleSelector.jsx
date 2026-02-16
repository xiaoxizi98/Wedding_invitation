import React from 'react';

const StyleSelector = ({ templates, selectedStyle, onSelect, customPrompt, onCustomPromptChange, enableChildhood, onChildhoodChange }) => {
    return (
        <div className="form-section">
            <div className="section-title">2. 选择设计风格</div>

            <div className="styles-grid">
                {templates.map(template => (
                    <div
                        key={template.id}
                        className={`style-card ${selectedStyle === template.id ? 'selected' : ''}`}
                        onClick={() => onSelect(template.id)}
                    >
                        <div className="style-color-dot" style={{ backgroundColor: template.preview_color }}></div>
                        <div style={{ fontWeight: 'bold', marginBottom: 4 }}>{template.name}</div>
                        <div style={{ fontSize: '0.8rem', opacity: 0.7 }}>{template.description}</div>
                    </div>
                ))}
            </div>

            <div style={{ marginTop: 20 }}>
                <label className="form-label">自定义要求 (可选)</label>
                <textarea
                    className="custom-prompt-input"
                    placeholder="例如：稍微增加一些复古元素，字体使用手写体..."
                    rows={3}
                    value={customPrompt}
                    onChange={(e) => onCustomPromptChange(e.target.value)}
                />

                <div className="checkbox-container" style={{ marginTop: 15, display: 'flex', alignItems: 'center' }}>
                    <input
                        type="checkbox"
                        id="childhood-check"
                        checked={enableChildhood}
                        onChange={(e) => onChildhoodChange(e.target.checked)}
                        style={{ width: 'auto', marginRight: 10, transform: 'scale(1.2)' }}
                    />
                    <label htmlFor="childhood-check" style={{ fontSize: '0.95rem', cursor: 'pointer' }}>
                        ✨ 生成 AI 童年合照 (基于新人照片生成Q版/复古童年照)
                    </label>
                </div>
            </div>
        </div>
    );
};

export default StyleSelector;
