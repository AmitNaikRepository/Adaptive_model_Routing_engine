import axios from 'axios';
import type { Analytics, QueryRequest, QueryResponse, SummaryStats } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const apiService = {
  // Query endpoints
  async processQuery(request: QueryRequest): Promise<QueryResponse> {
    const response = await api.post<QueryResponse>('/query', request);
    return response.data;
  },

  async analyzeQuery(query: string) {
    const response = await api.post('/analyze', { query });
    return response.data;
  },

  // Analytics endpoints
  async getAnalytics(startDate?: string, endDate?: string): Promise<Analytics> {
    const params: Record<string, string> = {};
    if (startDate) params.start_date = startDate;
    if (endDate) params.end_date = endDate;

    const response = await api.get<Analytics>('/analytics', { params });
    return response.data;
  },

  async getSummaryStats(): Promise<SummaryStats> {
    const response = await api.get<SummaryStats>('/stats/summary');
    return response.data;
  },

  // Health check
  async healthCheck() {
    const response = await api.get('/health');
    return response.data;
  },
};
