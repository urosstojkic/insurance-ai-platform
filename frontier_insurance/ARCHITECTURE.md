# Frontier Insurance - AI-Powered Insurance Company Architecture

## Overview
Frontier Insurance is a fully autonomous insurance company powered by AI agents that handle all core business processes from quote to claim settlement.

## Core Agents

### 1. **Lead & Quote Agent**
- **Purpose**: Generate insurance quotes for prospective customers
- **Inputs**: Customer profile, coverage requirements, risk factors
- **Outputs**: Quote with premium, coverage details, risk classification
- **Events Consumed**: `QuoteRequested`
- **Events Produced**: `QuoteGenerated`, `ApplicationStarted`
- **KPIs**: Quote conversion rate, quote turnaround time

### 2. **Underwriting Agent**
- **Purpose**: Assess risk and make accept/decline/refer decisions
- **Inputs**: Application data, credit score, claims history, risk signals
- **Outputs**: Underwriting decision (Accept/Decline/Refer), risk tier, conditions
- **Events Consumed**: `ApplicationStarted`
- **Events Produced**: `UnderwritingCompleted`, `PolicyApproved`, `ApplicationDeclined`
- **KPIs**: Straight-through processing (STP) rate, loss ratio prediction accuracy

### 3. **Pricing Agent**
- **Purpose**: Calculate optimal premium based on risk and market factors
- **Inputs**: Risk profile, competitor rates, loss history, territory data
- **Outputs**: Final premium, discount eligibility, payment options
- **Events Consumed**: `UnderwritingCompleted`
- **Events Produced**: `PricingCompleted`
- **KPIs**: Price competitiveness, retention rate, profitability margin

### 4. **Policy Administration Agent**
- **Purpose**: Issue policies, manage endorsements, handle renewals
- **Inputs**: Approved application, payment confirmation
- **Outputs**: Policy document, policy number, effective dates
- **Events Consumed**: `PolicyApproved`, `PricingCompleted`
- **Events Produced**: `PolicyIssued`, `BillingInitiated`
- **KPIs**: Policy issuance time, policy accuracy rate

### 5. **Billing Agent**
- **Purpose**: Manage premium billing, payments, and collections
- **Inputs**: Policy details, payment schedule, customer payment
- **Outputs**: Invoice, payment confirmation, delinquency notices
- **Events Consumed**: `BillingInitiated`, `PaymentReceived`
- **Events Produced**: `InvoiceGenerated`, `PaymentProcessed`
- **KPIs**: Collection rate, days sales outstanding (DSO)

### 6. **Claims Intake Agent**
- **Purpose**: Receive and validate first notice of loss (FNOL)
- **Inputs**: Claim report, policy lookup, initial damage assessment
- **Outputs**: Claim number, completeness check, routing decision
- **Events Consumed**: `ClaimReported`
- **Events Produced**: `ClaimRegistered`, `ClaimRouted`
- **KPIs**: Intake time, claim registration accuracy

### 7. **Claims Adjuster Agent**
- **Purpose**: Investigate, evaluate, and settle claims
- **Inputs**: Claim details, policy coverage, damage evidence, fraud signals
- **Outputs**: Settlement decision, payment amount, denial reason
- **Events Consumed**: `ClaimRouted`
- **Events Produced**: `ClaimSettled`, `ClaimDenied`, `FraudFlagged`
- **KPIs**: Average settlement time, claim leakage, customer satisfaction

### 8. **Fraud Detection Agent**
- **Purpose**: Identify suspicious claims and applications
- **Inputs**: Claim patterns, application data, network analysis
- **Outputs**: Fraud risk score, investigation triggers, red flags
- **Events Consumed**: `ClaimRegistered`, `ApplicationStarted`
- **Events Produced**: `FraudFlagged`, `InvestigationRequired`
- **KPIs**: Fraud detection rate, false positive rate, recovery amount

### 9. **Customer Service Agent**
- **Purpose**: Handle customer inquiries and service requests
- **Inputs**: Customer query, policy information, account history
- **Outputs**: Response, service action, escalation if needed
- **Events Consumed**: `CustomerInquiry`
- **Events Produced**: `InquiryResolved`, `ServiceRequestCreated`
- **KPIs**: First contact resolution, customer satisfaction (NPS), response time

### 10. **Risk Analytics Agent**
- **Purpose**: Monitor portfolio risk and recommend pricing/underwriting adjustments
- **Inputs**: Claims data, policy data, external risk factors
- **Outputs**: Risk reports, pricing recommendations, underwriting rule updates
- **Events Consumed**: `ClaimSettled`, `PolicyIssued`
- **Events Produced**: `RiskReportGenerated`, `RuleUpdateProposed`
- **KPIs**: Loss ratio, combined ratio, predictive accuracy

### 11. **Compliance Agent**
- **Purpose**: Ensure regulatory compliance across all operations
- **Inputs**: Transaction data, regulatory requirements, audit triggers
- **Outputs**: Compliance reports, violation alerts, corrective actions
- **Events Consumed**: All major events (monitoring)
- **Events Produced**: `ComplianceViolationDetected`, `AuditReportGenerated`
- **KPIs**: Compliance rate, regulatory violations, audit findings

## Event Model

### Event Categories

**Quote & Application Events**
- `QuoteRequested`
- `QuoteGenerated`
- `ApplicationStarted`
- `UnderwritingCompleted`
- `PolicyApproved`
- `ApplicationDeclined`

**Policy Events**
- `PricingCompleted`
- `PolicyIssued`
- `PolicyRenewed`
- `PolicyCancelled`

**Billing Events**
- `BillingInitiated`
- `InvoiceGenerated`
- `PaymentReceived`
- `PaymentProcessed`
- `PaymentOverdue`

**Claims Events**
- `ClaimReported`
- `ClaimRegistered`
- `ClaimRouted`
- `ClaimSettled`
- `ClaimDenied`
- `FraudFlagged`

**Service & Risk Events**
- `CustomerInquiry`
- `InquiryResolved`
- `RiskReportGenerated`
- `ComplianceViolationDetected`

## Core Workflows

### Workflow 1: New Business (Quote to Policy)
```
Customer Request → Lead & Quote Agent → Underwriting Agent → Pricing Agent → 
Policy Admin Agent → Billing Agent → Policy Issued
```

**Parallel Checks:**
- Fraud Detection Agent monitors application
- Compliance Agent validates regulatory requirements

### Workflow 2: Claims Processing
```
Claim Report → Claims Intake Agent → Fraud Detection Agent → Claims Adjuster Agent → 
Settlement/Denial → Billing Agent (if applicable)
```

**Parallel Updates:**
- Risk Analytics Agent updates loss data
- Customer Service Agent notifies customer

### Workflow 3: Customer Service Request
```
Customer Inquiry → Customer Service Agent → [Route to appropriate agent] → 
Action Completed → Customer Notified
```

### Workflow 4: Portfolio Risk Monitoring
```
[Continuous] → Risk Analytics Agent → [Analyze patterns] → 
Pricing/Underwriting recommendations → Agents update rules
```

## Folder Structure

```
frontier_insurance/
├── README.md                 # How to run, what to expect
├── ARCHITECTURE.md           # This file
├── .env.example             # Environment variables template
├── .env                     # Actual environment variables
├── workflow_newbusiness.py  # Quote to policy workflow
├── workflow_claims.py       # Claims processing workflow
├── workflow_fullcycle.py    # End-to-end: quote → claim → settlement
├── models.py                # Pydantic models for all data structures
├── data/
│   ├── customers.csv        # Mock customer data
│   ├── policies.csv         # Mock policy data
│   └── claims.csv           # Mock claims data
└── output/                  # Generated reports and results
```

## Key Design Decisions

1. **Agent Framework Alignment**: Using Microsoft Agent Framework's WorkflowBuilder, executor pattern, and Pydantic response formats
2. **DevUI Integration**: All workflows runnable in DevUI for visual debugging
3. **Structured Outputs**: Every agent returns strongly-typed Pydantic models
4. **State Management**: Module-level variables for shared state (workflow context)
5. **Realistic Scenarios**: Mock data reflects real insurance business cases
6. **Observable Execution**: Extensive logging for transparency
7. **Modular Workflows**: Separate workflows for different business processes

## KPI Dashboard (Conceptual)

Each agent tracks and reports:
- **Efficiency**: Processing time, STP rate
- **Quality**: Accuracy, customer satisfaction
- **Financial**: Loss ratio, profitability, cost per transaction
- **Compliance**: Regulatory adherence, audit findings

## Assumptions

1. All agents run in-process (no distributed system)
2. Data storage is in-memory or CSV files
3. No real payment processing or external integrations
4. Simplified regulatory rules (not jurisdiction-specific)
5. Mock credit scores and risk data
6. Azure OpenAI is the LLM provider
