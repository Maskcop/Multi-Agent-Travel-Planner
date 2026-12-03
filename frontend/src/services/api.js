
import axios from "axios";

const api = axios.create({
  baseURL: "",
  timeout: 120000,
  headers: {
    "Content-Type": "application/json",
  },
});

export const generateTravelPlan = async (userId, query) => {
  const response = await api.post("/api/plan", {
    user_id: userId,
    query: query,
  });

  return response.data;
};

export const submitApproval = async (
  threadId,
  approved,
  feedback = ""
) => {
  const response = await api.post("/api/approve", {
    thread_id: threadId,
    approved,
    feedback,
  });

  return response.data;
};

export default api;
