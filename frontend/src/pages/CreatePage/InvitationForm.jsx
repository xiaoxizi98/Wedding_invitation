import React from 'react';

const InvitationForm = ({ formData, onChange }) => {
    const handleChange = (e) => {
        const { name, value } = e.target;
        onChange(name, value);
    };

    return (
        <div className="form-section">
            <div className="section-title">3. 填写婚礼信息</div>

            <div className="form-row">
                <div className="form-group">
                    <label className="form-label">新郎姓名</label>
                    <input
                        className="form-input"
                        name="groom_name"
                        value={formData.groom_name}
                        onChange={handleChange}
                        placeholder="例如：李雷"
                    />
                </div>
                <div className="form-group">
                    <label className="form-label">新娘姓名</label>
                    <input
                        className="form-input"
                        name="bride_name"
                        value={formData.bride_name}
                        onChange={handleChange}
                        placeholder="例如：韩梅梅"
                    />
                </div>
            </div>

            <div className="form-row">
                <div className="form-group">
                    <label className="form-label">婚礼日期</label>
                    <input
                        type="date"
                        className="form-input"
                        name="date"
                        value={formData.date}
                        onChange={handleChange}
                    />
                </div>
                <div className="form-group">
                    <label className="form-label">婚礼时间</label>
                    <input
                        type="time"
                        className="form-input"
                        name="time"
                        value={formData.time}
                        onChange={handleChange}
                    />
                </div>
            </div>

            <div className="form-group">
                <label className="form-label">婚礼地点</label>
                <input
                    className="form-input"
                    name="venue"
                    value={formData.venue}
                    onChange={handleChange}
                    placeholder="例如：北京希尔顿酒店宴会厅"
                />
            </div>

            <div className="form-group">
                <label className="form-label">邀请语</label>
                <textarea
                    className="form-textarea"
                    name="message"
                    rows={4}
                    value={formData.message}
                    onChange={handleChange}
                    placeholder="诚邀您参加我们的婚礼..."
                />
            </div>
        </div>
    );
};

export default InvitationForm;
