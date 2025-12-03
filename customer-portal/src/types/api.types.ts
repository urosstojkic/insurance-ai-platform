/**
 * Type definitions for Frontier Insurance API
 */

export interface Customer {
  id: string;
  name: string;
  email: string;
  phone: string;
  address: string;
  age: number;
  occupation?: string;
  creditScore?: number;
  maritalStatus?: string;
  created_at?: string;
  updated_at?: string;
}

export interface CustomerRegistration {
  name: string;
  email: string;
  phone: string;
  address: string;
  age: number;
  occupation?: string;
  maritalStatus?: string;
  creditScore?: number;
}

export interface QuoteRequest {
  customer_info: {
    name: string;
    age: number;
    email: string;
    phone: string;
    address: string;
    occupation?: string;
    creditScore?: number;
    maritalStatus?: string;
    priorClaimsCount?: number;
    yearsClaimFree?: number;
  };
  coverage_type: 'Auto' | 'Home' | 'Life' | 'Health';
  coverage_amount?: number;
}

export interface Quote {
  quote_id: string;
  customer_name: string;
  coverage_type: string;
  coverage_amount: string;
  annual_premium: string;
  monthly_premium: string;
  risk_classification: 'Preferred' | 'Standard' | 'Substandard' | 'Declined';
  coverage_details: string[];
  exclusions: string[];
  quote_expiration_date: string;
  next_steps: string;
}

export interface ClaimRequest {
  description: string;
  policy_number?: string;
  customer_name?: string;
  customer_id?: string;
  estimated_amount?: number;
}

export interface Claim {
  id: string;
  claim_number: string;
  policy_number: string;
  customer_name: string;
  description: string;
  estimated_amount?: number;
  status: 'processing' | 'approved' | 'denied' | 'investigating';
  decision?: string;
  settlement_amount?: string;
  fraud_score?: number;
  created_at: string;
  updated_at: string;
}

export interface Policy {
  id: string;
  policy_number: string;
  customer_id: string;
  coverage_type: string;
  coverage_amount: number;
  annual_premium: number;
  effective_date: string;
  expiration_date?: string;
  status: 'active' | 'pending' | 'expired' | 'cancelled';
  created_at: string;
  decision?: string;
}

export interface WorkflowResponse {
  workflow_id: string;
  status: string;
  result?: any;
  message: string;
  timestamp: string;
}

export interface WorkflowExecution {
  id: string;
  workflow_id: string;
  workflow_name: string;
  workflow_type: 'claim' | 'quote';
  status: string;
  input_data: any;
  output_data?: any;
  created_at: string;
  updated_at: string;
  completed_at?: string;
}

export interface WorkflowStep {
  execution_id: string;
  step_number: number;
  agent_name: string;
  agent_type: string;
  input_summary: string;
  output_data: any;
  status: 'completed' | 'failed' | 'running';
  started_at: string;
  completed_at: string;
  duration_ms: number;
}
