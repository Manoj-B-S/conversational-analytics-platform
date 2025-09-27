import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const uploadFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  
  return response.data;
};

export const queryData = async (fileId, query) => {
  const response = await api.post('/query', {
    file_id: fileId,
    query: query,
  });
  
  return response.data;
};

export const getFileInfo = async (fileId) => {
  const response = await api.get(`/files/${fileId}`);
  return response.data;
};

export const getDataPreview = async (fileId, limit = 10) => {
  const response = await api.get(`/files/${fileId}/preview?limit=${limit}`);
  return response.data;
};

export default api;