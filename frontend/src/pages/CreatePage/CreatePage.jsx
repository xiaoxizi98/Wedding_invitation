import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useImageUpload } from '../../hooks/useImageUpload';
import { getTemplates, generateInvitation } from '../../services/api';
import ImageUploader from './ImageUploader';
import StyleSelector from './StyleSelector';
import InvitationForm from './InvitationForm';
import './CreatePage.css';

const CreatePage = () => {
    const navigate = useNavigate();

    // Hooks
    const {
        files, previews, handleFileSelect, removeFile, upload, uploading, uploadError
    } = useImageUpload();

    const [submitting, setSubmitting] = useState(false);
    const [genError, setGenError] = useState(null);

    // Local State
    const [templates, setTemplates] = useState([]);
    const [selectedStyle, setSelectedStyle] = useState("");
    const [customPrompt, setCustomPrompt] = useState("");
    const [enableChildhood, setEnableChildhood] = useState(false);
    const [formData, setFormData] = useState({
        groom_name: "李雷",
        bride_name: "韩梅梅",
        date: "2026-12-22",
        time: "12:00",
        venue: "北京王府大酒店",
        message: "诚邀您参加我们的婚礼，见证我们的幸福时刻。"
    });
    const [formError, setFormError] = useState(null);

    // Fetch templates on mount
    useEffect(() => {
        getTemplates().then(data => {
            setTemplates(data);
            if (data && data.length > 0) setSelectedStyle(data[0].id);
        }).catch(console.error);
    }, []);

    const handleFormChange = (name, value) => {
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleSubmit = async () => {
        setFormError(null);

        // Validation
        if (files.length === 0) {
            setFormError("请至少上传一张照片");
            return;
        }
        if (!selectedStyle) {
            setFormError("请选择一种设计风格");
            return;
        }
        if (!formData.groom_name || !formData.bride_name || !formData.date) {
            setFormError("请填写完整的新人姓名和婚礼日期");
            return;
        }

        try {
            setSubmitting(true);
            setGenError(null);

            // 1. Upload Photos
            const photoIds = await upload();

            // 2. Build request
            const generateRequest = {
                photo_ids: photoIds,
                style_prompt: customPrompt,
                invitation_info: formData,
                enable_childhood_photo: enableChildhood
            };

            // Enhance prompt with selected style info
            const styleObj = templates.find(t => t.id === selectedStyle);
            if (styleObj) {
                generateRequest.style_prompt = `[风格: ${styleObj.name}, ${styleObj.description}] ${customPrompt}`;
            }

            // 3. POST to backend (do NOT subscribe to SSE here)
            const { task_id } = await generateInvitation(generateRequest);

            // 4. Navigate to Preview (PreviewPage will handle SSE)
            navigate(`/preview/${task_id}`);

        } catch (e) {
            setFormError(e.message || "生成失败，请重试");
        } finally {
            setSubmitting(false);
        }
    };

    const isSubmitting = uploading || submitting;

    return (
        <div className="create-page-container">
            <h1 className="create-page-title">创建您的请帖</h1>

            <ImageUploader
                onFileSelect={handleFileSelect}
                previews={previews}
                onRemove={removeFile}
                error={uploadError}
            />

            <StyleSelector
                templates={templates}
                selectedStyle={selectedStyle}
                onSelect={setSelectedStyle}
                customPrompt={customPrompt}
                onCustomPromptChange={setCustomPrompt}
                enableChildhood={enableChildhood}
                onChildhoodChange={setEnableChildhood}
            />

            <InvitationForm
                formData={formData}
                onChange={handleFormChange}
            />

            {(formError || genError) && (
                <div className="error-message">
                    {formError || genError}
                </div>
            )}

            <button
                className="submit-btn"
                onClick={handleSubmit}
                disabled={isSubmitting}
            >
                {isSubmitting ? (uploading ? "正在上传照片..." : "正在提交任务...") : "✨ 开始生成请帖"}
            </button>
        </div>
    );
};

export default CreatePage;
