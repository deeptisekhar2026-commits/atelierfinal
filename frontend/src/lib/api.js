import axios from "axios";

const BACKEND = process.env.REACT_APP_BACKEND_URL;
export const API = `${BACKEND}/api`;

const client = axios.create({ baseURL: API });

client.interceptors.request.use((config) => {
  const token = localStorage.getItem("atelier_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export const login = (password) => client.post("/auth/login", { password }).then((r) => r.data);
export const me = () => client.get("/auth/me").then((r) => r.data);
export const publicConfig = () => client.get("/config/public").then((r) => r.data);
export const getConfig = () => client.get("/config").then((r) => r.data);
export const setActiveMonth = (class_id, month) => client.put("/config/active-month", { class_id, month }).then((r) => r.data);
export const setTheme = (theme) => client.put("/config/theme", theme).then((r) => r.data);
export const setTimings = (class_id, hours) => client.put("/config/timings", { class_id, hours }).then((r) => r.data);
export const setCircular = (text) => client.put("/config/circular", { text }).then((r) => r.data);
export const changePassword = (role, new_password) => client.put("/config/password", { role, new_password }).then((r) => r.data);
export const getActiveCurriculum = () => client.get("/curriculum/active").then((r) => r.data);
export const getCurriculum = (class_id, month) => client.get(`/curriculum/${class_id}/${month}`).then((r) => r.data);
export const updateCurriculum = (class_id, month, curriculum) => client.put(`/curriculum/${class_id}/${month}`, { curriculum }).then((r) => r.data);
export const regenerate = (class_id, month) => client.post(`/curriculum/regenerate`, null, { params: { class_id, month } }).then((r) => r.data);

export const excelDownloadUrl = (class_id, month) => {
  const token = localStorage.getItem("atelier_token");
  return { url: `${API}/curriculum/${class_id}/${month}/excel`, token };
};
