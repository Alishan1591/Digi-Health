
import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000/api",
  headers: {
    "Content-Type": "application/json",
  },
});

// Attach JWT token automatically
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

// AUTH APIs
export const registerUser = async (data) => {
  const response = await api.post("/auth/register", data);
  return response.data;
};

export const loginUser = async (data) => {
  const response = await api.post("/auth/login", data);
  return response.data;
};

export const getCurrentUser = async () => {
  const response = await api.get("/auth/me");
  return response.data;
};

// UPDATE PATIENT PROFILE
export const updatePatientProfile = async (data) => {
  const response = await api.patch("/auth/profile", data);

  // Keep updated user information in localStorage
  localStorage.setItem("user", JSON.stringify(response.data));

  return response.data;
};

export const logoutUser = async () => {
  try {
    await api.post("/auth/logout");
  } finally {
    localStorage.removeItem("access_token");
    localStorage.removeItem("user");
  }
};

// DISEASE SCHEMA
export const getDiseaseSchema = async (disease) => {
  const response = await api.get(
    `/predictions/schema/${disease.toLowerCase()}`
  );

  return response.data;
};

// MEDICAL REPORT EXTRACTION
export const extractMedicalReport = async (disease, file) => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await api.post(
    `/predictions/extract/${disease.toLowerCase()}`,
    formData,
    {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    }
  );

  return response.data;
};

// CREATE PREDICTION
export const createDiseasePrediction = async (disease, features) => {
  const response = await api.post(
    `/predictions/${disease.toLowerCase()}`,
    { features }
  );

  return response.data;
};

// PREDICTION HISTORY
export const getPredictionHistory = async () => {
  const response = await api.get("/predictions/history");
  return response.data;
};

// SINGLE PREDICTION DETAILS
export const getPredictionDetail = async (predictionId) => {
  const response = await api.get(
    `/predictions/${predictionId}/detail`
  );

  return response.data;
};

// DOWNLOAD PDF REPORT
export const downloadPredictionReport = async (predictionId) => {
  const response = await api.get(
    `/predictions/${predictionId}/report`,
    { responseType: "blob" }
  );

  const blob = new Blob([response.data], {
    type: "application/pdf",
  });

  const url = window.URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = `disease_prediction_report_${predictionId}.pdf`;

  document.body.appendChild(link);
  link.click();
  link.remove();

  window.URL.revokeObjectURL(url);
};

export default api;
