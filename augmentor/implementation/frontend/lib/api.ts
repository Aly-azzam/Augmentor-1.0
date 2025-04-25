import axios from 'axios';

// Base API client
const apiClient = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Video API
export const videoApi = {
  // Upload a video file
  uploadVideo: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await axios.post('/api/videos/upload/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },
  
  // List all uploaded videos
  listVideos: async () => {
    const response = await apiClient.get('/videos/list/');
    return response.data;
  },
  
  // Get video details
  getVideoInfo: async (fileId: string) => {
    const response = await apiClient.get(`/videos/${fileId}`);
    return response.data;
  },
  
  // Delete a video
  deleteVideo: async (fileId: string) => {
    const response = await apiClient.delete(`/videos/${fileId}`);
    return response.data;
  },
};

// Analysis API
export const analysisApi = {
  // Start video analysis
  startAnalysis: async (videoId: string, analyzers: string[]) => {
    const response = await apiClient.post('/analysis/start/', {
      video_id: videoId,
      analyzers,
    });
    return response.data;
  },
  
  // Get analysis status
  getAnalysisStatus: async (analysisId: string) => {
    const response = await apiClient.get(`/analysis/status/${analysisId}`);
    return response.data;
  },
  
  // Get analysis results
  getAnalysisResults: async (analysisId: string) => {
    const response = await apiClient.get(`/analysis/results/${analysisId}`);
    return response.data;
  },
};

// Visualization API
export const visualizationApi = {
  // Generate visualizations
  generateVisualization: async (analysisId: string, visualizations: any[]) => {
    const response = await apiClient.post('/visualization/generate/', {
      analysis_id: analysisId,
      visualizations,
    });
    return response.data;
  },
  
  // Get visualization status
  getVisualizationStatus: async (visualizationId: string) => {
    const response = await apiClient.get(`/visualization/status/${visualizationId}`);
    return response.data;
  },
  
  // Get visualization templates
  getVisualizationTemplates: async () => {
    const response = await apiClient.get('/visualization/templates/');
    return response.data;
  },
};

export default {
  video: videoApi,
  analysis: analysisApi,
  visualization: visualizationApi,
}; 