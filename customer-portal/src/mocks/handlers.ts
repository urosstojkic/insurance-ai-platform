/**
 * Mock API Handlers using MSW (Mock Service Worker)
 * These handlers simulate the Azure-deployed backend APIs for local development
 */

import { http, HttpResponse, delay } from 'msw';
import type { 
  QuoteRequest, 
  ClaimRequest, 
  WorkflowResponse,
  Claim,
  Policy,
  WorkflowExecution,
  WorkflowStep,
  Customer,
  CustomerRegistration
} from '../types/api.types';

// Mock data storage
const mockCustomers: Customer[] = [
  {
    id: 'john.doe@example.com',
    name: 'John Doe',
    email: 'john.doe@example.com',
    phone: '+1 (555) 123-4567',
    address: '123 Main St, San Francisco, CA 94105',
    age: 35,
    occupation: 'Software Engineer',
    maritalStatus: 'married',
    creditScore: 750,
    created_at: new Date(Date.now() - 365 * 24 * 60 * 60 * 1000).toISOString(),
  },
];

const mockClaims: Claim[] = [
  {
    id: 'CLM-001',
    claim_number: 'CLM-2024-00001',
    policy_number: 'POL-2024-00001',
    customer_name: 'john.doe@example.com',
    description: 'Minor fender bender in parking lot. Rear bumper damage.',
    estimated_amount: 2500,
    status: 'approved',
    decision: 'APPROVE',
    settlement_amount: '$2,250.00',
    fraud_score: 12,
    created_at: new Date(Date.now() - 15 * 24 * 60 * 60 * 1000).toISOString(),
    updated_at: new Date(Date.now() - 14 * 24 * 60 * 60 * 1000).toISOString(),
  },
  {
    id: 'CLM-002',
    claim_number: 'CLM-2024-00002',
    policy_number: 'POL-2024-00002',
    customer_name: 'john.doe@example.com',
    description: 'Water damage from burst pipe in basement.',
    estimated_amount: 5000,
    status: 'processing',
    fraud_score: 8,
    created_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
    updated_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
  },
];

const mockPolicies: Policy[] = [
  {
    id: 'POL-001',
    policy_number: 'POL-2024-00001',
    customer_id: 'john.doe@example.com',
    coverage_type: 'Auto',
    coverage_amount: 100000,
    annual_premium: 1250,
    effective_date: '2024-01-01',
    expiration_date: '2025-01-01',
    status: 'active',
    created_at: new Date(Date.now() - 320 * 24 * 60 * 60 * 1000).toISOString(),
  },
  {
    id: 'POL-002',
    policy_number: 'POL-2024-00002',
    customer_id: 'john.doe@example.com',
    coverage_type: 'Home',
    coverage_amount: 250000,
    annual_premium: 850,
    effective_date: '2024-02-15',
    expiration_date: '2025-02-15',
    status: 'active',
    created_at: new Date(Date.now() - 280 * 24 * 60 * 60 * 1000).toISOString(),
  },
  {
    id: 'POL-003',
    policy_number: 'POL-2023-00156',
    customer_id: 'john.doe@example.com',
    coverage_type: 'Life',
    coverage_amount: 500000,
    annual_premium: 1800,
    effective_date: '2023-06-01',
    expiration_date: '2033-06-01',
    status: 'active',
    created_at: new Date(Date.now() - 540 * 24 * 60 * 60 * 1000).toISOString(),
  },
];

// const mockWorkflows: WorkflowExecution[] = [];

// Helper to generate IDs
const generateId = (prefix: string) => {
  const timestamp = new Date().toISOString().replace(/[-:T.]/g, '').slice(0, 14);
  return `${prefix}-${timestamp}`;
};

export const handlers = [
  // Health check
  http.get('/api/health', async () => {
    return HttpResponse.json({
      status: 'healthy',
      mode: 'mock',
      timestamp: new Date().toISOString(),
    });
  }),

  // Generate Quote
  http.post('/api/quotes/generate', async ({ request }) => {
    await delay(2000); // Simulate processing time
    
    const body = await request.json() as QuoteRequest;
    const workflowId = generateId('QTE');
    
    // Simulate quote generation
    const quote = {
      quote_id: workflowId,
      customer_name: body.customer_info.name,
      coverage_type: body.coverage_type,
      coverage_amount: `$${body.coverage_amount || 100000}`,
      annual_premium: '$1,250.00',
      monthly_premium: '$104.17',
      risk_classification: body.customer_info.age < 25 ? 'Standard' : 'Preferred' as const,
      coverage_details: [
        `${body.coverage_type} insurance coverage`,
        'Liability protection',
        'Comprehensive coverage',
      ],
      exclusions: ['Pre-existing conditions', 'Intentional damage'],
      quote_expiration_date: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
      next_steps: 'Review quote and proceed with application',
    };

    const response: WorkflowResponse = {
      workflow_id: workflowId,
      status: 'completed',
      message: 'Quote generated successfully',
      result: {
        quote,
        status: 'completed',
        policy_number: workflowId,
        annual_premium: '$1,250.00',
      },
      timestamp: new Date().toISOString(),
    };

    // Add to mock policies
    mockPolicies.push({
      id: workflowId,
      policy_number: workflowId,
      customer_id: body.customer_info.email,
      coverage_type: body.coverage_type,
      coverage_amount: body.coverage_amount || 100000,
      annual_premium: 1250,
      effective_date: new Date().toISOString().split('T')[0],
      status: 'pending',
      created_at: new Date().toISOString(),
    });

    return HttpResponse.json(response);
  }),

  // Process Claim (FNOL)
  http.post('/api/claims/process', async ({ request }) => {
    await delay(2500); // Simulate processing time
    
    const body = await request.json() as ClaimRequest;
    const workflowId = generateId('CLM');
    
    // Simulate claim processing
    const claim: Claim = {
      id: workflowId,
      claim_number: workflowId,
      policy_number: body.policy_number || 'UNKNOWN',
      customer_name: body.customer_name || 'Unknown Customer',
      description: body.description,
      estimated_amount: body.estimated_amount,
      status: 'approved',
      decision: 'APPROVE',
      settlement_amount: `$${(body.estimated_amount || 5000) * 0.9}`,
      fraud_score: 15,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };

    mockClaims.push(claim);

    const response: WorkflowResponse = {
      workflow_id: workflowId,
      status: 'completed',
      message: 'Claim processed successfully',
      result: {
        claim_number: workflowId,
        status: 'completed',
        decision: 'APPROVE',
        settlement_amount: claim.settlement_amount,
        fraud_score: 15,
        intake: {
          claim_number: workflowId,
          severity: 'Moderate',
          routing_decision: 'Standard',
        },
      },
      timestamp: new Date().toISOString(),
    };

    return HttpResponse.json(response);
  }),

  // Get specific claim
  http.get('/api/claims/:claimId', async ({ params }) => {
    const { claimId } = params;
    const claim = mockClaims.find(c => c.id === claimId || c.claim_number === claimId);
    
    if (!claim) {
      return HttpResponse.json(
        { error: 'Claim not found' },
        { status: 404 }
      );
    }

    return HttpResponse.json(claim);
  }),

  // Get workflow execution details
  http.get('/api/workflows/:workflowId', async ({ params }) => {
    await delay(500);
    const { workflowId } = params;
    
    const workflow: WorkflowExecution = {
      id: workflowId as string,
      workflow_id: workflowId as string,
      workflow_name: workflowId?.toString().startsWith('CLM') ? 'claims_processing' : 'quote_generation',
      workflow_type: workflowId?.toString().startsWith('CLM') ? 'claim' : 'quote',
      status: 'completed',
      input_data: {},
      output_data: {},
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      completed_at: new Date().toISOString(),
    };

    return HttpResponse.json(workflow);
  }),

  // Get workflow steps
  http.get('/api/workflows/:workflowId/steps', async ({ params }) => {
    await delay(500);
    const { workflowId } = params;
    
    const isClaimWorkflow = workflowId?.toString().startsWith('CLM');
    
    const steps: WorkflowStep[] = isClaimWorkflow ? [
      {
        execution_id: workflowId as string,
        step_number: 1,
        agent_name: 'Claims Intake Agent',
        agent_type: 'intake',
        input_summary: 'Process First Notice of Loss and validate claim information',
        output_data: { 
          claim_number: workflowId, 
          status: 'completed',
          is_valid: true,
          policy_verified: true,
          customer_verified: true,
          initial_estimate: 5000
        },
        status: 'completed',
        started_at: new Date(Date.now() - 3000).toISOString(),
        completed_at: new Date(Date.now() - 2500).toISOString(),
        duration_ms: 500,
      },
      {
        execution_id: workflowId as string,
        step_number: 2,
        agent_name: 'Fraud Detection Agent',
        agent_type: 'fraud_detection',
        input_summary: 'Analyze claim for potential fraud indicators and risk factors',
        output_data: { 
          fraud_score: 15, 
          risk_level: 'Low',
          flags: [],
          recommendation: 'Proceed with standard processing'
        },
        status: 'completed',
        started_at: new Date(Date.now() - 2500).toISOString(),
        completed_at: new Date(Date.now() - 1500).toISOString(),
        duration_ms: 1000,
      },
      {
        execution_id: workflowId as string,
        step_number: 3,
        agent_name: 'Claims Adjuster Agent',
        agent_type: 'adjudication',
        input_summary: 'Review claim details and determine settlement amount',
        output_data: { 
          decision: 'approved', 
          settlement_amount: 4500,
          findings: 'Claim is valid and well-documented. Damage assessment confirms estimated repair costs. No coverage exclusions apply.',
          next_steps: 'Settlement check will be issued within 3-5 business days'
        },
        status: 'completed',
        started_at: new Date(Date.now() - 1500).toISOString(),
        completed_at: new Date(Date.now() - 500).toISOString(),
        duration_ms: 1000,
      },
      {
        execution_id: workflowId as string,
        step_number: 4,
        agent_name: 'Billing & Payment Agent',
        agent_type: 'payment',
        input_summary: 'Process settlement payment to claimant',
        output_data: { 
          payment_id: `PAY-${workflowId}`, 
          status: 'completed',
          amount: 4500,
          method: 'Direct Deposit',
          expected_delivery: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString().split('T')[0]
        },
        status: 'completed',
        started_at: new Date(Date.now() - 500).toISOString(),
        completed_at: new Date().toISOString(),
        duration_ms: 500,
      },
    ] : [
      {
        execution_id: workflowId as string,
        step_number: 1,
        agent_name: 'Quote Agent',
        agent_type: 'quote',
        input_summary: 'Generate personalized insurance quote based on customer profile',
        output_data: { 
          quote_id: workflowId, 
          premium: 1250,
          coverage_amount: 100000,
          deductible: 500,
          decision: 'approved',
          reason: 'Customer profile meets standard underwriting criteria'
        },
        status: 'completed',
        started_at: new Date(Date.now() - 2000).toISOString(),
        completed_at: new Date(Date.now() - 1500).toISOString(),
        duration_ms: 500,
      },
      {
        execution_id: workflowId as string,
        step_number: 2,
        agent_name: 'Underwriting Agent',
        agent_type: 'underwriting',
        input_summary: 'Assess customer risk factors and make underwriting decision',
        output_data: { 
          decision: 'approved', 
          risk_score: 35,
          risk_tier: 'Preferred',
          factors: [
            'Clean driving record for 5+ years',
            'Homeowner with stable employment',
            'No prior claims history',
            'Excellent credit score'
          ]
        },
        status: 'completed',
        started_at: new Date(Date.now() - 1500).toISOString(),
        completed_at: new Date(Date.now() - 1000).toISOString(),
        duration_ms: 500,
      },
      {
        execution_id: workflowId as string,
        step_number: 3,
        agent_name: 'Pricing Agent',
        agent_type: 'pricing',
        input_summary: 'Calculate final premium with applicable discounts',
        output_data: { 
          premium: 1250,
          base_premium: 1450,
          discounts_applied: [
            { name: 'Safe Driver', amount: 150 },
            { name: 'Multi-Policy', amount: 50 }
          ],
          decision: 'completed'
        },
        status: 'completed',
        started_at: new Date(Date.now() - 1000).toISOString(),
        completed_at: new Date(Date.now() - 500).toISOString(),
        duration_ms: 500,
      },
      {
        execution_id: workflowId as string,
        step_number: 4,
        agent_name: 'Policy Admin Agent',
        agent_type: 'policy_admin',
        input_summary: 'Generate policy documents and finalize application',
        output_data: { 
          policy_number: workflowId,
          status: 'completed',
          documents_generated: ['Policy Declaration', 'Coverage Summary', 'Terms & Conditions'],
          effective_date: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
          next_steps: 'Policy documents sent via email. Coverage begins on effective date.'
        },
        status: 'completed',
        started_at: new Date(Date.now() - 500).toISOString(),
        completed_at: new Date().toISOString(),
        duration_ms: 500,
      },
    ];

    return HttpResponse.json({ steps });
  }),

  // Get customer policies (custom endpoint for UI)
  http.get('/api/customer/policies', async ({ request }) => {
    await delay(500);
    const url = new URL(request.url);
    const customerId = url.searchParams.get('customer_id');
    
    const policies = customerId 
      ? mockPolicies.filter(p => p.customer_id === customerId)
      : mockPolicies;

    return HttpResponse.json({ policies });
  }),

  // Get customer claims (custom endpoint for UI)
  http.get('/api/customer/claims', async ({ request }) => {
    await delay(500);
    const url = new URL(request.url);
    const customerId = url.searchParams.get('customer_id');
    
    const claims = customerId 
      ? mockClaims.filter(c => c.customer_name === customerId)
      : mockClaims;

    return HttpResponse.json({ claims });
  }),

  // Customer registration
  http.post('/api/customers/register', async ({ request }) => {
    await delay(800);
    const body = await request.json() as CustomerRegistration;

    // Check if customer already exists
    const exists = mockCustomers.find(c => c.email === body.email);
    if (exists) {
      return HttpResponse.json(
        { detail: 'Customer with this email already exists' },
        { status: 409 }
      );
    }

    // Create new customer
    const newCustomer: Customer = {
      id: body.email,
      ...body,
      creditScore: body.creditScore || Math.floor(Math.random() * 200) + 600,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };

    mockCustomers.push(newCustomer);

    return HttpResponse.json({
      customer: newCustomer,
      message: 'Customer registered successfully'
    });
  }),

  // Get customer by ID
  http.get('/api/customers/:customerId', async ({ params }) => {
    await delay(300);
    const { customerId } = params;
    const customer = mockCustomers.find(c => c.id === customerId || c.email === customerId);

    if (!customer) {
      return HttpResponse.json(
        { detail: 'Customer not found' },
        { status: 404 }
      );
    }

    return HttpResponse.json({ customer });
  }),

  // Check if customer exists by email
  http.get('/api/customers/email/:email', async ({ params }) => {
    await delay(300);
    const { email } = params;
    const customer = mockCustomers.find(c => c.email === email);

    return HttpResponse.json({
      exists: !!customer,
      customer: customer || null
    });
  }),
];
