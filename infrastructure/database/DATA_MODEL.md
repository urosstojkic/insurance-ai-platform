# Frontier Insurance - Data Model & Entity Relationship Diagram

## Overview
This document describes the comprehensive data model for Frontier Insurance, designed to support an advanced AI-Agent Native insurance platform with scalable Azure-based databases.

## Design Principles
- **Schema-first approach** for clear contracts and validation
- **Scalability** - supports both Azure Cosmos DB (NoSQL) and Azure SQL Database
- **Event-driven architecture** - all state changes emit events
- **Audit trail** - complete history of all changes
- **Agent-friendly** - structured for AI agent consumption and reasoning

## Core Entities

### 1. Customer (Policyholder)

**Purpose**: Master data for all insurance customers

**Attributes**:
- `customer_id` (PK): Unique identifier (UUID)
- `first_name`: Customer first name
- `last_name`: Customer last name
- `date_of_birth`: Date of birth
- `email`: Primary email address
- `phone`: Primary phone number
- `address`: Full address object (street, city, state, zip, country)
- `credit_score`: Current credit score (300-850)
- `occupation`: Current occupation
- `marital_status`: Single/Married/Divorced/Widowed
- `risk_profile`: Computed risk profile (Preferred/Standard/Substandard)
- `customer_since`: Date when customer first enrolled
- `status`: Active/Inactive/Suspended
- `created_at`: Timestamp of record creation
- `updated_at`: Timestamp of last update
- `created_by`: Agent/system that created record
- `updated_by`: Agent/system that last updated record

**Relationships**:
- Has many Policies (1:N)
- Has many Claims (1:N through Policies)
- Has many Interactions (1:N)
- Has many Documents (1:N)

**Indexes**:
- Primary: customer_id
- Secondary: email (unique), phone
- Search: last_name, first_name

---

### 2. Policy

**Purpose**: Insurance policy contracts

**Attributes**:
- `policy_id` (PK): Unique policy identifier (UUID)
- `policy_number`: Human-readable policy number (e.g., POL-2025-001234)
- `customer_id` (FK): Reference to Customer
- `product_id` (FK): Reference to Product
- `coverage_type`: Auto/Home/Life/Health/Commercial
- `coverage_amount`: Total coverage limit
- `deductible`: Policy deductible amount
- `annual_premium`: Annual premium amount
- `monthly_premium`: Monthly premium amount
- `payment_frequency`: Annual/Semi-Annual/Quarterly/Monthly
- `effective_date`: Policy effective date
- `expiration_date`: Policy expiration date
- `status`: Quote/Pending/Active/Lapsed/Cancelled/Expired
- `risk_tier`: Low/Medium/High/Unacceptable
- `underwriting_decision`: APPROVE/DECLINE/REFER
- `fraud_score`: Fraud risk score (0-100)
- `discount_percentage`: Total discount applied
- `discounts_applied`: Array of discount codes applied
- `terms_conditions`: Reference to T&C document
- `agent_id` (FK): Assigned agent/broker
- `created_at`: Timestamp
- `updated_at`: Timestamp
- `created_by`: Creating agent
- `updated_by`: Last updating agent

**Relationships**:
- Belongs to Customer (N:1)
- Belongs to Product (N:1)
- Has many Claims (1:N)
- Has many Premium Transactions (1:N)
- Has many Endorsements (1:N)
- Has many Documents (1:N)

**Indexes**:
- Primary: policy_id
- Secondary: policy_number (unique), customer_id, status
- Search: policy_number, customer_id, effective_date

---

### 3. Product

**Purpose**: Insurance product catalog

**Attributes**:
- `product_id` (PK): Unique product identifier
- `product_code`: Short code (e.g., AUTO-BASIC, HOME-PREMIUM)
- `product_name`: Display name
- `category`: Auto/Home/Life/Health/Commercial
- `description`: Product description
- `base_premium_rate`: Base rate for pricing
- `coverage_limits`: Default coverage limits
- `available_deductibles`: Array of deductible options
- `available_discounts`: Array of applicable discounts
- `underwriting_rules`: Reference to rule engine
- `pricing_factors`: Array of rating factors
- `is_active`: Boolean
- `effective_date`: Product launch date
- `retirement_date`: Product sunset date (nullable)
- `created_at`: Timestamp
- `updated_at`: Timestamp

**Relationships**:
- Has many Policies (1:N)

---

### 4. Claim

**Purpose**: Insurance claim records (FNOL to settlement)

**Attributes**:
- `claim_id` (PK): Unique claim identifier (UUID)
- `claim_number`: Human-readable (e.g., CLM-2025-001234)
- `policy_id` (FK): Reference to Policy
- `customer_id` (FK): Reference to Customer (denormalized for speed)
- `claim_type`: Auto/Property/Bodily Injury/Theft/Natural Disaster/Other
- `incident_date`: Date of loss
- `reported_date`: Date claim was reported (FNOL)
- `claim_description`: Initial claim narrative
- `loss_location`: Address/coordinates of incident
- `claimed_amount`: Amount claimed by customer
- `estimated_amount`: Initial adjuster estimate
- `reserved_amount`: Financial reserve set aside
- `settled_amount`: Final settlement amount (0 if denied)
- `deductible_applied`: Deductible amount
- `status`: Reported/Registered/Investigating/Approved/Denied/Settled/Closed
- `decision`: APPROVE/PARTIAL_APPROVE/DENY/INVESTIGATE
- `denial_reason`: Reason if denied
- `fraud_score`: Fraud risk score (0-100)
- `fraud_flags`: Array of fraud indicators
- `severity`: Minor/Moderate/Major/Catastrophic
- `routing`: Fast Track/Standard/Complex/Fraud Review
- `assigned_adjuster_id` (FK): Assigned claims adjuster agent
- `settlement_date`: Date claim was settled
- `payment_date`: Date payment was issued
- `payment_method`: Check/ACH/Wire
- `created_at`: Timestamp
- `updated_at`: Timestamp
- `created_by`: Creating agent
- `updated_by`: Last updating agent

**Relationships**:
- Belongs to Policy (N:1)
- Belongs to Customer (N:1)
- Has many Claim Events (1:N)
- Has many Documents (1:N)
- Assigned to Agent (N:1)

**Indexes**:
- Primary: claim_id
- Secondary: claim_number (unique), policy_id, customer_id, status
- Search: claim_number, incident_date, reported_date

---

### 5. Agent (System Agent/Human Agent/Broker)

**Purpose**: Track all agents in the system (AI and human)

**Attributes**:
- `agent_id` (PK): Unique agent identifier
- `agent_type`: AI_Agent/Human_Agent/Broker/System
- `agent_name`: Display name
- `agent_role`: Quote/Underwriting/Claims/Fraud/Pricing/Service/Admin
- `specialization`: Area of expertise
- `capabilities`: Array of capabilities/permissions
- `performance_metrics`: KPI tracking object
- `is_active`: Boolean
- `assigned_region`: Geographic assignment
- `license_number`: Professional license (for human agents)
- `created_at`: Timestamp
- `updated_at`: Timestamp

**Relationships**:
- Has many Policies (1:N)
- Has many Claims (1:N)
- Has many Workflow Executions (1:N)

---

### 6. Workflow Execution

**Purpose**: Track all workflow runs for observability and audit

**Attributes**:
- `execution_id` (PK): Unique execution identifier
- `workflow_name`: Name of workflow (NewBusiness/ClaimsProcessing/etc.)
- `workflow_version`: Version of workflow executed
- `trigger_type`: Manual/API/Event/Schedule/Copilot
- `trigger_source`: Source system/user
- `input_data`: JSON of workflow input
- `output_data`: JSON of workflow output
- `status`: Running/Completed/Failed/Cancelled
- `start_time`: Execution start timestamp
- `end_time`: Execution end timestamp
- `duration_ms`: Execution duration in milliseconds
- `steps_executed`: Array of agent steps
- `decision_points`: Array of key decisions made
- `errors`: Array of errors encountered
- `cost_estimate`: Estimated cost (tokens/API calls)
- `created_at`: Timestamp

**Relationships**:
- May reference Policy (N:1)
- May reference Claim (N:1)
- Has many Workflow Steps (1:N)

---

### 7. Workflow Step

**Purpose**: Individual agent execution within a workflow

**Attributes**:
- `step_id` (PK): Unique step identifier
- `execution_id` (FK): Parent workflow execution
- `agent_id` (FK): Agent that executed this step
- `step_name`: Name of step
- `step_order`: Sequence in workflow
- `input_data`: JSON of step input
- `output_data`: JSON of step output
- `status`: Running/Completed/Failed/Skipped
- `start_time`: Step start timestamp
- `end_time`: Step end timestamp
- `duration_ms`: Step duration
- `token_count`: Tokens used (if LLM)
- `decision_made`: Key decision from this step
- `confidence_score`: Confidence in decision (0-100)
- `rationale`: Agent's reasoning
- `errors`: Any errors

**Relationships**:
- Belongs to Workflow Execution (N:1)
- References Agent (N:1)

---

### 8. Event

**Purpose**: Event log for event-driven architecture

**Attributes**:
- `event_id` (PK): Unique event identifier
- `event_type`: QuoteRequested/PolicyIssued/ClaimReported/PaymentProcessed/etc.
- `event_category`: Quote/Policy/Claim/Payment/Service/Risk/Compliance
- `event_timestamp`: When event occurred
- `aggregate_type`: Customer/Policy/Claim/Payment
- `aggregate_id`: ID of the entity this event relates to
- `event_data`: JSON payload
- `source_agent_id` (FK): Agent that generated event
- `correlation_id`: For tracking related events
- `causation_id`: Event that caused this event
- `is_processed`: Boolean - has event been consumed
- `processed_at`: When event was processed
- `created_at`: Timestamp

**Relationships**:
- References source Agent (N:1)
- May reference aggregate entities (Policy/Claim/etc.)

**Indexes**:
- Primary: event_id
- Secondary: event_type, aggregate_id, event_timestamp
- Partition key (Cosmos DB): event_category

---

### 9. Premium Transaction

**Purpose**: All premium payments and billing

**Attributes**:
- `transaction_id` (PK): Unique transaction identifier
- `policy_id` (FK): Reference to Policy
- `customer_id` (FK): Reference to Customer
- `transaction_type`: Premium/Refund/Adjustment
- `amount`: Transaction amount
- `payment_method`: Credit Card/ACH/Check/Wire
- `payment_status`: Pending/Completed/Failed/Reversed
- `due_date`: Payment due date
- `payment_date`: Actual payment date
- `invoice_number`: Related invoice
- `billing_period_start`: Start of billing period
- `billing_period_end`: End of billing period
- `created_at`: Timestamp
- `processed_by`: Agent that processed payment

**Relationships**:
- Belongs to Policy (N:1)
- Belongs to Customer (N:1)

---

### 10. Document

**Purpose**: All documents associated with customers, policies, claims

**Attributes**:
- `document_id` (PK): Unique document identifier
- `document_type`: Application/Policy/Claim/Photo/Invoice/Correspondence
- `document_name`: File name
- `document_url`: Storage URL (Azure Blob Storage)
- `document_size`: File size in bytes
- `mime_type`: File type
- `related_entity_type`: Customer/Policy/Claim
- `related_entity_id`: ID of related entity
- `uploaded_by`: Agent/user who uploaded
- `upload_date`: Upload timestamp
- `is_verified`: Boolean
- `metadata`: Additional metadata JSON

**Relationships**:
- May relate to Customer (N:1)
- May relate to Policy (N:1)
- May relate to Claim (N:1)

---

### 11. Interaction

**Purpose**: Customer service interactions and communications

**Attributes**:
- `interaction_id` (PK): Unique interaction identifier
- `customer_id` (FK): Reference to Customer
- `interaction_type`: Call/Email/Chat/Portal/Copilot
- `interaction_date`: When interaction occurred
- `channel`: Phone/Email/Web/Mobile/Copilot
- `subject`: Interaction subject/topic
- `description`: Full interaction notes
- `handled_by_agent_id` (FK): Agent that handled interaction
- `resolution_status`: Open/In Progress/Resolved/Escalated
- `sentiment`: Positive/Neutral/Negative
- `satisfaction_score`: CSAT score (1-5)
- `created_at`: Timestamp
- `resolved_at`: Resolution timestamp

**Relationships**:
- Belongs to Customer (N:1)
- Handled by Agent (N:1)

---

## Entity Relationship Diagram (ERD)

```
┌─────────────────┐
│    CUSTOMER     │
│  (Policyholder) │
├─────────────────┤
│ customer_id (PK)│───┐
│ first_name      │   │
│ last_name       │   │
│ email           │   │
│ credit_score    │   │
│ risk_profile    │   │
│ customer_since  │   │
└─────────────────┘   │
         │            │
         │ 1          │
         │            │
         │ N          │
         ▼            │
┌─────────────────┐   │
│     POLICY      │   │
├─────────────────┤   │
│ policy_id (PK)  │   │
│ customer_id (FK)│───┘
│ product_id (FK) │───┐
│ policy_number   │   │
│ coverage_type   │   │
│ annual_premium  │   │
│ status          │   │
│ risk_tier       │   │
└─────────────────┘   │
         │            │
         │ 1          │
         │            │
         │ N          │
         ▼            │
┌─────────────────┐   │
│      CLAIM      │   │
├─────────────────┤   │
│ claim_id (PK)   │   │
│ policy_id (FK)  │───┘
│ claim_number    │
│ claim_type      │
│ claimed_amount  │
│ settled_amount  │
│ fraud_score     │
│ status          │
└─────────────────┘
         │
         │ 1
         │
         │ N
         ▼
┌─────────────────┐       ┌─────────────────┐
│  CLAIM_EVENT    │       │     PRODUCT     │
├─────────────────┤       ├─────────────────┤
│ event_id (PK)   │       │ product_id (PK) │
│ claim_id (FK)   │       │ product_code    │
│ event_type      │       │ product_name    │
│ event_data      │       │ category        │
│ timestamp       │       │ base_rate       │
└─────────────────┘       └─────────────────┘
                                   │
                                   │
                          ┌────────┘
                          │
┌─────────────────┐       │        ┌─────────────────┐
│      AGENT      │       │        │ WORKFLOW_EXEC   │
├─────────────────┤       │        ├─────────────────┤
│ agent_id (PK)   │───┐   │        │ execution_id(PK)│
│ agent_type      │   │   │        │ workflow_name   │
│ agent_role      │   │   │        │ trigger_source  │
│ capabilities    │   │   │        │ status          │
│ is_active       │   │   │        │ start_time      │
└─────────────────┘   │   │        │ duration_ms     │
                      │   │        └─────────────────┘
                      │   │                 │
                      │   │                 │ 1
                      │   │                 │
                      │   │                 │ N
                      │   │                 ▼
                      │   │        ┌─────────────────┐
                      │   │        │ WORKFLOW_STEP   │
                      │   │        ├─────────────────┤
                      │   └────────│ step_id (PK)    │
                      │            │ execution_id(FK)│
                      │            │ agent_id (FK)   │
                      │            │ step_order      │
                      │            │ decision_made   │
                      │            │ confidence      │
                      │            └─────────────────┘
                      │
                      │
┌─────────────────┐ │   ┌─────────────────┐
│  INTERACTION    │ │   │PREMIUM_TRANS    │
├─────────────────┤ │   ├─────────────────┤
│ interaction_id  │ │   │ transaction_id  │
│ customer_id (FK)│ │   │ policy_id (FK)  │
│ agent_id (FK)   │─┘   │ amount          │
│ channel         │     │ payment_status  │
│ sentiment       │     │ due_date        │
└─────────────────┘     └─────────────────┘

┌─────────────────┐     ┌─────────────────┐
│     EVENT       │     │    DOCUMENT     │
├─────────────────┤     ├─────────────────┤
│ event_id (PK)   │     │ document_id (PK)│
│ event_type      │     │ document_type   │
│ aggregate_type  │     │ document_url    │
│ aggregate_id    │     │ entity_type     │
│ event_data      │     │ entity_id       │
│ timestamp       │     │ uploaded_by     │
└─────────────────┘     └─────────────────┘
```

## Database Implementation Options

### Option 1: Azure Cosmos DB (NoSQL)

**Benefits**:
- Global distribution for low latency
- Automatic scaling
- Native JSON support
- Flexible schema evolution
- Event sourcing friendly

**Recommended Containers**:
- `customers` - Partition key: `/customer_id`
- `policies` - Partition key: `/customer_id`
- `claims` - Partition key: `/policy_id`
- `events` - Partition key: `/event_category`
- `workflow_executions` - Partition key: `/workflow_name`
- `documents` - Partition key: `/related_entity_type`

### Option 2: Azure SQL Database

**Benefits**:
- ACID transactions
- Complex joins and queries
- Strong consistency
- Familiar SQL syntax
- Rich indexing options

**Recommended Schema**: See `sql_schema.sql`

### Option 3: Hybrid Approach (Recommended)

**Azure Cosmos DB** for:
- Events (event sourcing)
- Workflow executions (high write throughput)
- Documents metadata (flexible schema)

**Azure SQL Database** for:
- Customers, Policies, Claims (relational integrity)
- Premium transactions (ACID compliance)
- Reporting and analytics queries

## Data Access Patterns

1. **Customer Lookup**: By customer_id, email, phone
2. **Policy Retrieval**: By policy_number, customer_id
3. **Claims Search**: By claim_number, policy_id, status, date range
4. **Event Stream**: By event_type, aggregate_id, time range
5. **Workflow History**: By workflow_name, trigger_source, date range
6. **Agent Performance**: By agent_id, date range, KPI metrics

## Audit & Compliance

All entities include:
- `created_at`, `created_by` - Creation audit
- `updated_at`, `updated_by` - Update audit
- Event log captures all state changes
- Immutable event store for compliance
- Document retention policies

## Migration from CSV

Current CSV files map to entities:
- `customers.csv` → Customer table
- `policies.csv` → Policy table
- `claims.csv` → Claim table

Migration script: `migrate_csv_to_db.py`

## Next Steps

1. Review and approve data model
2. Choose database implementation (Cosmos/SQL/Hybrid)
3. Create database provisioning scripts (Bicep)
4. Implement repository pattern for data access
5. Create migration utilities
6. Set up monitoring and alerting
