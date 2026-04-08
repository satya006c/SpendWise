import axios from "axios";

const API = axios.create({
  baseURL: "http://127.0.0.1:8001",
  timeout: 10000,
  headers: {
    "Content-Type": "application/json",
  },
});

// Add response interceptor for better error handling
API.interceptors.response.use(
  (response) => response,
  (error) => {
    if (!error.response) {
      // Network error
      console.error("Network Error: Backend is not running at http://127.0.0.1:8001");
    }
    return Promise.reject(error);
  }
);

export default API;