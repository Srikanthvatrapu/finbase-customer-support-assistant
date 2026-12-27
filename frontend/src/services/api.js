
import axios from "axios";

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000",
    timeout: 60000,
    headers: {
        "Content-Type": "application/json",
    },
});

export const sendMessage = async (question) => {
    const response = await api.post("/api/chat", {
        question: question,
    });

    return response.data;
};

export const checkBackendHealth = async () => {
    const response = await api.get("/api/health");
    return response.data;
};

export default api;
