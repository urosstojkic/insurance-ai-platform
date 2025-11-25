/**
 * API Configuration
 * 
 * Switch between mock API (local development) and real Azure API
 */

export const API_CONFIG = {
  // Set to 'mock' for local development, 'azure' for production
  MODE: (import.meta.env.VITE_API_MODE || 'mock') as 'mock' | 'azure',
  
  // Azure API endpoint (from your deployment)
  AZURE_API_URL: import.meta.env.VITE_AZURE_API_URL || 'https://your-azure-api.azurewebsites.net',
  
  // Local API URL (if running FastAPI locally)
  LOCAL_API_URL: import.meta.env.VITE_LOCAL_API_URL || 'http://localhost:8000',
};

export const getApiUrl = () => {
  if (API_CONFIG.MODE === 'mock') {
    return '/api'; // MSW will intercept these
  }
  
  // For Azure, append /api to the base URL
  return `${API_CONFIG.AZURE_API_URL}/api`;
};

export const isMockMode = () => API_CONFIG.MODE === 'mock';
