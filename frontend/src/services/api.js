// Use relative path to leverage Vite proxy
const API_BASE = "/api";

const getHeaders = (contentType = "application/json") => {
  const headers = {};
  if (contentType) {
    headers["Content-Type"] = contentType;
  }
  const token = localStorage.getItem("token");
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  return headers;
};

export const uploadPhotos = async (files) => {
    const formData = new FormData();
    // Array.from in case it's a FileList
    Array.from(files).forEach((file) => formData.append("photos", file));

    // For FormData, do NOT set Content-Type manually as browser handles boundary
    // But we need headers for Auth if needed (currently backend upload is open, but we can send token anyway)
    const token = localStorage.getItem("token");
    const headers = token ? { "Authorization": `Bearer ${token}` } : {};

    const response = await fetch(`${API_BASE}/upload`, {
        method: "POST",
        headers,
        body: formData,
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Upload failed");
    }

    return response.json();
};

export const generateInvitation = async (data) => {
    const response = await fetch(`${API_BASE}/generate`, {
        method: "POST",
        headers: getHeaders(),
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Generation failed");
    }

    return response.json();
};

export const getTemplates = async () => {
    const response = await fetch(`${API_BASE}/templates`);
    if (!response.ok) throw new Error("Failed to fetch templates");
    return response.json();
};

export const listInvitations = async () => {
    const response = await fetch(`${API_BASE}/invitations`, {
        headers: getHeaders(),
    });
    if (response.status === 401) {
        throw new Error("Unauthorized");
    }
    if (!response.ok) throw new Error("Failed to fetch invitations");
    return response.json();
};

export const getInvitationMeta = async (id) => {
    const response = await fetch(`${API_BASE}/invitation/${id}`, {
        headers: getHeaders(),
    });
    if (response.status === 401) throw new Error("Unauthorized");
    if (!response.ok) throw new Error("Invitation not found");
    return response.json();
};

export const toggleFavorite = async (id) => {
    const response = await fetch(`${API_BASE}/invitation/${id}/favorite`, {
        method: "POST",
        headers: getHeaders(),
    });
    if (response.status === 401) throw new Error("Unauthorized");
    if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || "Failed to toggle favorite");
    }
    return response.json();
};

export const subscribeToStatus = (taskId, onMessage, onError) => {
    const url = `${API_BASE}/status/${taskId}`;
    const eventSource = new EventSource(url);

    eventSource.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            onMessage(data);
            if (data.status === "done" || data.status === "error") {
                eventSource.close();
            }
        } catch (e) {
            console.error("Parse error", e);
        }
    };

    eventSource.onerror = (err) => {
        if (onError) onError(err);
        eventSource.close();
    };

    return () => {
        eventSource.close();
    };
};
