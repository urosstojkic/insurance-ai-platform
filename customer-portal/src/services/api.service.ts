/**
 * API Client Service
 * Handles all API requests with automatic switching between mock and real APIs
 */

import axios, { AxiosInstance } from 'axios';
import { getApiUrl } from '../config/api.config';
import type {
  QuoteRequest,
  ClaimRequest,
  WorkflowResponse,
  Claim,
  Policy,
  WorkflowExecution,
  WorkflowStep,
  Customer,
  CustomerRegistration,
} from '../types/api.types';

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: getApiUrl(),
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => {
        console.log(`API Response: ${response.status} ${response.config.url}`);
        return response;
      },
      (error) => {
        console.error('API Error:', error.response?.data || error.message);
        return Promise.reject(error);
      }
    );
  }

  // Health check
  async healthCheck() {
    const response = await this.client.get('/health');
    return response.data;
  }

  // Quote endpoints
  async generateQuote(request: QuoteRequest): Promise<WorkflowResponse> {
    const response = await this.client.post('/quotes/generate', request);
    return response.data;
  }

  // Claim endpoints
  async submitClaim(request: ClaimRequest): Promise<WorkflowResponse> {
    const response = await this.client.post('/claims/process', request);
    return response.data;
  }

  async getClaim(claimId: string): Promise<Claim> {
    const response = await this.client.get(`/claims/${claimId}`);
    return response.data;
  }

  // Workflow endpoints
  async getWorkflow(workflowId: string): Promise<WorkflowExecution> {
    const response = await this.client.get(`/workflows/${workflowId}`);
    return response.data;
  }

  async getWorkflowSteps(workflowId: string): Promise<WorkflowStep[]> {
    const response = await this.client.get(`/workflows/${workflowId}/steps`);
    return response.data.steps || response.data;
  }

  // Customer-specific endpoints
  async getCustomerPolicies(customerId: string): Promise<Policy[]> {
    const response = await this.client.get('/customer/policies', {
      params: { customer_id: customerId },
    });
    return response.data.policies || response.data;
  }

  async getCustomerClaims(customerId: string): Promise<Claim[]> {
    const response = await this.client.get('/customer/claims', {
      params: { customer_id: customerId },
    });
    return response.data.claims || response.data;
  }

  // Customer registration and management
  async registerCustomer(customer: CustomerRegistration): Promise<Customer> {
    const response = await this.client.post('/customers/register', customer);
    return response.data.customer;
  }

  async getCustomer(customerId: string): Promise<Customer> {
    const response = await this.client.get(`/customers/${customerId}`);
    return response.data.customer;
  }

  async checkCustomerExists(email: string): Promise<{ exists: boolean; customer: Customer | null }> {
    const response = await this.client.get(`/customers/email/${email}`);
    return response.data;
  }

  async provideAdditionalQuoteInfo(workflowId: string, additionalData: Record<string, any>): Promise<any> {
    const response = await this.client.patch(`/quotes/${workflowId}/provide-info`, additionalData);
    return response.data;
  }
}

// Export singleton instance
export const apiClient = new ApiClient();
