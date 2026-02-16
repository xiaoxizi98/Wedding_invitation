import { useState, useCallback } from 'react';
import { uploadPhotos } from '../services/api';

export const useImageUpload = () => {
    const [files, setFiles] = useState([]);
    const [previews, setPreviews] = useState([]);
    const [uploading, setUploading] = useState(false);
    const [uploadError, setUploadError] = useState(null);
    const [uploadedIds, setUploadedIds] = useState([]);

    const handleFileSelect = useCallback((selectedFiles) => {
        // selectedFiles is usually a FileList or Array
        const newFilesList = Array.from(selectedFiles);

        // Validation: Max 3 files
        if (files.length + newFilesList.length > 20) {
            setUploadError("最多只能上传 20 张照片");
            return;
        }

        // Basic type validation
        const validTypes = ['image/jpeg', 'image/png', 'image/webp'];
        const invalidFile = newFilesList.find(f => !validTypes.includes(f.type));
        if (invalidFile) {
            setUploadError("不支持的文件格式，请上传 JPG/PNG/WEBP");
            return;
        }

        const newPreviews = newFilesList.map(file => URL.createObjectURL(file));

        setFiles(prev => [...prev, ...newFilesList]);
        setPreviews(prev => [...prev, ...newPreviews]);
        setUploadError(null);
    }, [files]);

    const removeFile = useCallback((index) => {
        setFiles(prev => prev.filter((_, i) => i !== index));
        setPreviews(prev => {
            // Revoke URL to avoid memory leak
            if (prev[index]) URL.revokeObjectURL(prev[index]);
            return prev.filter((_, i) => i !== index);
        });
    }, []);

    const upload = useCallback(async () => {
        if (files.length === 0) return [];
        setUploading(true);
        setUploadError(null);
        try {
            const { photo_ids } = await uploadPhotos(files);
            setUploadedIds(photo_ids);
            return photo_ids;
        } catch (e) {
            setUploadError(e.message);
            throw e;
        } finally {
            setUploading(false);
        }
    }, [files]);

    return {
        files,
        previews,
        handleFileSelect,
        removeFile,
        upload,
        uploading,
        uploadError,
        uploadedIds
    };
};
