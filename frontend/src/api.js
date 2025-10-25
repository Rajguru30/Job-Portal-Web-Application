import axios from "axios";
const API = axios.create({ baseURL: process.env.REACT_APP_API_URL || "http://localhost:5000" });

export const register = (payload) => API.post("/auth/register", payload);
export const login = (payload) => API.post("/auth/login", payload);
export const uploadResume = (token, file) => {
  let form = new FormData();
  form.append("file", file);
  return API.post("/resume/upload", form, { headers: { Authorization: `Bearer ${token}`, "Content-Type": "multipart/form-data" }});
};
export const listJobs = () => API.get("/jobs");
export const recommend = (userId) => API.get(`/jobs/recommend/${userId}`);
export const applyJob = (token, jobId) => API.post(`/apply/${jobId}`, {}, { headers: { Authorization: `Bearer ${token}`}});
export const createJob = (token, payload) => API.post("/jobs", payload, { headers: { Authorization: `Bearer ${token}` }});
