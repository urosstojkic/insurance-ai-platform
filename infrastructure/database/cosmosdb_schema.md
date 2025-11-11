# Frontier Insurance - Azure Cosmos DB Schema Design

## Overview
This document describes the Azure Cosmos DB implementation for Frontier Insurance's AI-Agent Native platform. Cosmos DB is recommended for high-throughput event-driven workloads and flexible schema evolution.

## Database Configuration

**Database Name**: `frontier-insurance`

**Consistency Level**: Session (recommended for single-region deployment)

**Throughput Model**: Autoscale (400-4000 RU/s per container)

## Container Design

### Container 1: customers
**Purpose**: Customer master data

**Partition Key**: `/customer_id`

**Indexing Policy**:
```json
{
  "indexingMode": "consistent",
  "automatic": true,
  "includedPaths": [
    {
      "path": "/*"
    }
  ],
  "excludedPaths": [
    {
      "path": "/\"_etag\"/?"
    }
  ],
  "compositeIndexes": [
    [
      {
        "path": "/last_name",
        "order": "ascending"
      },
      {
        "path": "/first_name",
        "order": "ascending"
      }
    ]
  ]
}
```

**Document Schema**:
```json
{
  "id": "cust-uuid-here",
  "customer_id": "cust-uuid-here",
  "type": "customer",
  "first_name": "Alice",
  "last_name": "Johnson",
  "date_of_birth": "1990-01-15",
  "email": "alice.johnson@email.com",
  "phone": "+1-206-555-0123",
  "address": {
    "street": "123 Maple St",
    "city": "Seattle",
    "state": "WA",
    "zip": "98101",
    "country": "USA"
  },
  "credit_score": 750,
  "occupation": "Software Engineer",
  "marital_status": "Married",
  "risk_profile": "Preferred",
  "customer_since": "2020-01-15",
  "status": "Active",
  "created_at": "2020-01-15T10:30:00Z",
  "updated_at": "2024-11-11T10:30:00Z",
  "created_by": "System",
  "updated_by": "Quote Agent"
}
```

---

### Container 2: policies
**Purpose**: Insurance policies

**Partition Key**: `/customer_id` (for efficient customer queries)

**Indexing Policy**: Include policy_number, status, effective_date

**Document Schema**:
```json
{
  "id": "pol-uuid-here",
  "policy_id": "pol-uuid-here",
  "policy_number": "POL-2025-001234",
  "type": "policy",
  "customer_id": "cust-uuid-here",
  "product_id": "prod-uuid-here",
  "agent_id": "agent-uuid-here",
  "coverage_type": "Auto",
  "coverage_amount": 100000,
  "deductible": 1000,
  "annual_premium": 1500,
  "monthly_premium": 135,
  "payment_frequency": "Monthly",
  "effective_date": "2025-01-01",
  "expiration_date": "2026-01-01",
  "status": "Active",
  "risk_tier": "Low",
  "underwriting_decision": "APPROVE",
  "fraud_score": 15,
  "discount_percentage": 25,
  "discounts_applied": [
    "claim-free-10",
    "good-credit-10",
    "multi-policy-5"
  ],
  "terms_conditions_url": "https://storage.../policy-tc.pdf",
  "created_at": "2024-12-15T14:20:00Z",
  "updated_at": "2024-12-15T14:20:00Z",
  "created_by": "Policy Admin Agent",
  "updated_by": "Policy Admin Agent"
}
```

---

### Container 3: claims
**Purpose**: Insurance claims

**Partition Key**: `/policy_id` (for policy-related queries)

**TTL**: None (keep all claims for audit)

**Document Schema**:
```json
{
  "id": "claim-uuid-here",
  "claim_id": "claim-uuid-here",
  "claim_number": "CLM-2025-001234",
  "type": "claim",
  "policy_id": "pol-uuid-here",
  "customer_id": "cust-uuid-here",
  "assigned_adjuster_id": "agent-uuid-here",
  "claim_type": "Auto",
  "incident_date": "2024-11-01",
  "reported_date": "2024-11-02",
  "claim_description": "Rear-end collision at stoplight",
  "loss_location": "123 Main St, Seattle, WA 98101",
  "claimed_amount": 5000,
  "estimated_amount": 4500,
  "reserved_amount": 5000,
  "settled_amount": 4000,
  "deductible_applied": 1000,
  "status": "Settled",
  "decision": "APPROVE",
  "denial_reason": null,
  "fraud_score": 20,
  "fraud_flags": [
    "timing_suspicious"
  ],
  "severity": "Moderate",
  "routing": "Standard",
  "settlement_date": "2024-11-15",
  "payment_date": "2024-11-18",
  "payment_method": "ACH",
  "created_at": "2024-11-02T09:15:00Z",
  "updated_at": "2024-11-18T16:45:00Z",
  "created_by": "Claims Intake Agent",
  "updated_by": "Payment Agent"
}
```

---

### Container 4: events
**Purpose**: Event sourcing and audit trail

**Partition Key**: `/event_category` (for efficient category queries)

**TTL**: 7776000 seconds (90 days) for non-critical events

**Indexing Policy**: Optimized for time-series queries

**Document Schema**:
```json
{
  "id": "event-uuid-here",
  "event_id": "event-uuid-here",
  "type": "event",
  "event_type": "PolicyIssued",
  "event_category": "Policy",
  "event_timestamp": "2024-11-11T10:30:00Z",
  "aggregate_type": "Policy",
  "aggregate_id": "pol-uuid-here",
  "event_data": {
    "policy_number": "POL-2025-001234",
    "customer_id": "cust-uuid-here",
    "coverage_type": "Auto",
    "annual_premium": 1500,
    "effective_date": "2025-01-01"
  },
  "source_agent_id": "agent-uuid-here",
  "correlation_id": "workflow-exec-uuid",
  "causation_id": "prior-event-uuid",
  "is_processed": true,
  "processed_at": "2024-11-11T10:31:00Z",
  "created_at": "2024-11-11T10:30:00Z"
}
```

---

### Container 5: workflow_executions
**Purpose**: Workflow execution tracking and observability

**Partition Key**: `/workflow_name` (for workflow-type queries)

**TTL**: 2592000 seconds (30 days) for completed workflows

**Document Schema**:
```json
{
  "id": "exec-uuid-here",
  "execution_id": "exec-uuid-here",
  "type": "workflow_execution",
  "workflow_name": "NewBusinessWorkflow",
  "workflow_version": "2.0",
  "trigger_type": "Copilot",
  "trigger_source": "M365 Copilot - user@company.com",
  "input_data": {
    "customer_name": "Alice Johnson",
    "coverage_type": "Auto"
  },
  "output_data": {
    "policy_number": "POL-2025-001234",
    "decision": "APPROVE",
    "annual_premium": 1500
  },
  "status": "Completed",
  "start_time": "2024-11-11T10:30:00Z",
  "end_time": "2024-11-11T10:32:45Z",
  "duration_ms": 165000,
  "steps_executed": [
    {
      "step_name": "Quote Agent",
      "duration_ms": 15000,
      "status": "Completed"
    },
    {
      "step_name": "Underwriting Agent",
      "duration_ms": 20000,
      "status": "Completed"
    }
  ],
  "decision_points": [
    {
      "agent": "Underwriting Agent",
      "decision": "APPROVE",
      "confidence": 95
    }
  ],
  "errors": [],
  "cost_estimate": 0.15,
  "created_at": "2024-11-11T10:30:00Z"
}
```

---

### Container 6: workflow_steps
**Purpose**: Detailed step-by-step execution logs

**Partition Key**: `/execution_id` (co-locate steps with execution)

**TTL**: 2592000 seconds (30 days)

**Document Schema**:
```json
{
  "id": "step-uuid-here",
  "step_id": "step-uuid-here",
  "type": "workflow_step",
  "execution_id": "exec-uuid-here",
  "agent_id": "agent-uuid-here",
  "step_name": "Underwriting Agent",
  "step_order": 3,
  "input_data": {
    "quote": {...},
    "fraud_assessment": {...}
  },
  "output_data": {
    "decision": "APPROVE",
    "risk_tier": "Low",
    "risk_score": 25
  },
  "status": "Completed",
  "start_time": "2024-11-11T10:30:30Z",
  "end_time": "2024-11-11T10:30:50Z",
  "duration_ms": 20000,
  "token_count": 1250,
  "decision_made": "APPROVE - Low risk tier",
  "confidence_score": 95,
  "rationale": "Excellent credit score (750), no prior claims, safe occupation",
  "errors": []
}
```

---

### Container 7: documents
**Purpose**: Document metadata (actual files in Blob Storage)

**Partition Key**: `/related_entity_type`

**Document Schema**:
```json
{
  "id": "doc-uuid-here",
  "document_id": "doc-uuid-here",
  "type": "document",
  "document_type": "Policy",
  "document_name": "POL-2025-001234.pdf",
  "document_url": "https://frontierstorage.blob.core.windows.net/documents/policies/POL-2025-001234.pdf",
  "document_size": 245678,
  "mime_type": "application/pdf",
  "related_entity_type": "Policy",
  "related_entity_id": "pol-uuid-here",
  "uploaded_by": "Policy Admin Agent",
  "upload_date": "2024-11-11T10:32:00Z",
  "is_verified": true,
  "metadata": {
    "policy_number": "POL-2025-001234",
    "document_version": "1.0",
    "digital_signature": "sha256:abc123..."
  }
}
```

---

## Cosmos DB Provisioning Script

```bash
#!/bin/bash
# provision-cosmosdb.sh

RESOURCE_GROUP="frontier-insurance-rg"
ACCOUNT_NAME="frontier-insurance-cosmos"
DATABASE_NAME="frontier-insurance"
LOCATION="westus2"

# Create Cosmos DB account
az cosmosdb create \
  --name $ACCOUNT_NAME \
  --resource-group $RESOURCE_GROUP \
  --locations regionName=$LOCATION failoverPriority=0 \
  --default-consistency-level Session \
  --enable-automatic-failover false

# Create database
az cosmosdb sql database create \
  --account-name $ACCOUNT_NAME \
  --resource-group $RESOURCE_GROUP \
  --name $DATABASE_NAME

# Create containers
declare -a containers=(
  "customers:/customer_id:4000"
  "policies:/customer_id:4000"
  "claims:/policy_id:4000"
  "events:/event_category:10000"
  "workflow_executions:/workflow_name:4000"
  "workflow_steps:/execution_id:4000"
  "documents:/related_entity_type:4000"
)

for container_spec in "${containers[@]}"; do
  IFS=':' read -r container partition_key throughput <<< "$container_spec"
  
  az cosmosdb sql container create \
    --account-name $ACCOUNT_NAME \
    --resource-group $RESOURCE_GROUP \
    --database-name $DATABASE_NAME \
    --name $container \
    --partition-key-path $partition_key \
    --throughput $throughput
done

echo "Cosmos DB provisioned successfully!"
```

## Data Migration from CSV

See `migrate_csv_to_cosmosdb.py` for migration utility.

## Query Examples

### Get all active policies for a customer
```sql
SELECT * FROM c 
WHERE c.type = 'policy' 
  AND c.customer_id = 'cust-uuid-here' 
  AND c.status = 'Active'
```

### Get recent events for policy
```sql
SELECT * FROM c 
WHERE c.type = 'event' 
  AND c.aggregate_type = 'Policy'
  AND c.aggregate_id = 'pol-uuid-here'
ORDER BY c.event_timestamp DESC
```

### Get workflow execution history
```sql
SELECT * FROM c
WHERE c.type = 'workflow_execution'
  AND c.workflow_name = 'NewBusinessWorkflow'
  AND c.start_time >= '2024-11-01T00:00:00Z'
ORDER BY c.start_time DESC
```

## Performance Optimization

1. **Partition Strategy**: Align with query patterns (customer_id for policies, policy_id for claims)
2. **Indexing**: Use composite indexes for multi-field queries
3. **TTL**: Set TTL on ephemeral data (events, logs) to reduce storage costs
4. **Throughput**: Use autoscale for variable workloads
5. **Point Reads**: Use `id` and partition key for 1 RU reads

## Cost Estimation

**Base Configuration** (7 containers @ 4000 RU/s each):
- Throughput: ~$420/month
- Storage (100 GB): ~$25/month
- **Total**: ~$445/month

**Production Configuration** (with autoscale):
- Can scale down to 400 RU/s during low usage
- Expected: ~$200-600/month depending on load

## Security

- **Firewall**: Enable Azure Virtual Network integration
- **Keys**: Use Azure Key Vault for connection strings
- **RBAC**: Use Azure AD authentication for Cosmos DB
- **Encryption**: Enabled by default (at rest and in transit)
