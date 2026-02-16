import React, { useRef } from 'react';

const ImageUploader = ({ onFileSelect, previews, onRemove, error }) => {
    const fileInputRef = useRef(null);

    const handleDragOver = (e) => {
        e.preventDefault();
        e.stopPropagation();
        e.currentTarget.classList.add('dragging');
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        e.stopPropagation();
        e.currentTarget.classList.remove('dragging');
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        e.currentTarget.classList.remove('dragging');
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            onFileSelect(e.dataTransfer.files);
        }
    };

    return (
        <div className="form-section">
            <div className="section-title">1. 上传婚纱照 (最多 20 张)</div>

            <div
                className="image-uploader-area"
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
            >
                <input
                    type="file"
                    multiple
                    accept="image/*"
                    ref={fileInputRef}
                    style={{ display: 'none' }}
                    onChange={(e) => onFileSelect(e.target.files)}
                />
                <p>点击或拖拽上传照片</p>
                <p style={{ fontSize: '0.8rem', opacity: 0.7 }}>支持 JPG, PNG, WEBP (每张不超过 10MB)</p>
            </div>

            {error && <div className="error-message" style={{ marginTop: 10 }}>{error}</div>}

            {previews.length > 0 && (
                <div className="preview-grid">
                    {previews.map((src, index) => (
                        <div key={index} className="preview-item">
                            <img src={src} alt="Preview" />
                            <button
                                className="remove-btn"
                                onClick={(e) => { e.stopPropagation(); onRemove(index); }}
                            >
                                ✕
                            </button>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default ImageUploader;
