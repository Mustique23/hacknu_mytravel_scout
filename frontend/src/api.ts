import axios from 'axios';
import { Organization, OrganizationsResponse, StatsResponse } from './types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

export const api = {
  async getOrganizations(params?: {
    skip?: number;
    limit?: number;
    city?: string;
    accommodation_type?: string;
  }): Promise<OrganizationsResponse> {
    const response = await axios.get(`${API_BASE_URL}/organizations`, { params });
    return response.data;
  },

  async getOrganization(id: string): Promise<Organization> {
    const response = await axios.get(`${API_BASE_URL}/organizations/${id}`);
    return response.data;
  },

  async getStats(): Promise<StatsResponse> {
    const response = await axios.get(`${API_BASE_URL}/stats`);
    return response.data;
  },
};
