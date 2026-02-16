import { useState, useCallback, useRef } from 'react';
import { generateInvitation, subscribeToStatus } from '../services/api';

export const useGeneration = () => {
    const [status, setStatus] = useState("idle");
    const [progress, setProgress] = useState(0);
    const [message, setMessage] = useState("");
    const [invitationUrl, setInvitationUrl] = useState(null);
    const [error, setError] = useState(null);
    const stopTrackingRef = useRef(null);

    const startGeneration = useCallback(async (data) => {
        setStatus("submitting");
        setProgress(0);
        setError(null);
        setMessage("Uploading and starting generation...");
        setInvitationUrl(null);

        // Clean up previous SSE if any
        if (stopTrackingRef.current) stopTrackingRef.current();

        try {
            const { task_id } = await generateInvitation(data);
            setStatus("started");

            const stop = subscribeToStatus(task_id, (msg) => {
                setStatus(msg.status);
                if (typeof msg.progress === 'number') setProgress(msg.progress);
                if (msg.message) setMessage(msg.message);
                if (msg.invitation_url) setInvitationUrl(msg.invitation_url);

                if (msg.status === 'error') {
                    setError(msg.message || "Something went wrong.");
                }
            }, (err) => {
                console.error("SSE connection error:", err);
                // Only set error if we haven't finished successfully
                if (status !== 'done') {
                    // setError("Connection lost. Please refresh status manually.");
                }
            });
            stopTrackingRef.current = stop;
            return task_id;
        } catch (e) {
            setStatus("error");
            setError(e.message || "Failed to start generation.");
            throw e;
        }
    }, [status]); // Only re-create if really needed, normally []

    // Also a method to just track an existing task (e.g. on refresh inside PreviewPage)
    // Also a method to just track an existing task (e.g. on refresh inside PreviewPage)
    const trackTask = useCallback((taskId) => {
        if (stopTrackingRef.current) stopTrackingRef.current();

        setStatus("resuming");
        setMessage("Checking status...");

        // Try to fetch existing result first (in case it's already done and queue is gone)
        // However, we usually try SSE first. But if SSE fails immediately, we fallback.

        const stop = subscribeToStatus(taskId, (msg) => {
            setStatus(msg.status);
            if (typeof msg.progress === 'number') setProgress(msg.progress);
            if (msg.message) setMessage(msg.message);
            if (msg.invitation_url) setInvitationUrl(msg.invitation_url);

            if (msg.status === 'error') setError(msg.message);
        }, async (err) => {
            console.warn("SSE connection closed/failed, checking if task is already done...", err);

            // Fallback check: maybe it's already finished?
            try {
                // Import locally to avoid circular dep issues if any, or just use the imported one
                const { getInvitationMeta } = await import('../services/api');
                const meta = await getInvitationMeta(taskId);
                if (meta && meta.invitation_url) {
                    setInvitationUrl(meta.invitation_url);
                    setStatus("done");
                    setProgress(100);
                    setMessage("Generation completed (restored).");
                } else {
                    // If not found, then it's a real error
                    setError("Connection lost and task not found.");
                    setStatus("error");
                }
            } catch (e) {
                console.error("Fallback check failed:", e);
                setError("Task not found or expired. Please generate a new one.");
                setStatus("error");
            }
        });
        stopTrackingRef.current = stop;
    }, []);

    return { status, progress, message, invitationUrl, error, startGeneration, trackTask };
};
