# Agent Execution and Tracking Guide

This guide explains how the Frontier Insurance AI Platform executes AI agents and tracks their execution for full visibility and auditability.

## Overview

The platform now executes **real AI agents** for every API call, with full step-by-step tracking saved to Cosmos DB. This enables:

- **Complete Audit Trail**: See exactly which agents ran, what inputs they received, and what decisions they made
- **Performance Monitoring**: Track execution times for each agent
- **Debugging & Troubleshooting**: Investigate issues by reviewing agent outputs
- **Compliance & Governance**: Demonstrate AI decision-making transparency

## Architecture

```
API Request
    ↓
1. Create Initial Records (Cosmos DB)
    ↓
2. Execute Workflow with Agents
    ├─ Agent 1 (e.g., Claims Intake)
    │   └─ Save Step to workflow_steps
    ├─ Agent 2 (e.g., Fraud Detection)
    │   └─ Save Step to workflow_steps
    ├─ Agent 3 (e.g., Claims Adjuster)
    │   └─ Save Step to workflow_steps
    └─ Agent 4 (e.g., Payment)
        └─ Save Step to workflow_steps
    ↓
3. Update Final Records (Cosmos DB)
    ↓
Return Result
```

## Claims Processing Workflow

When you call `POST /api/claims/process`, the following agents execute in sequence:

### Agent 1: Claims Intake Agent
- **Purpose**: Validates FNOL (First Notice of Loss) and registers claim
- **Input**: Claim description, policy number, customer name
- **Output**: Claim number, severity, routing decision
- **Model**: ClaimIntake
- **Typical Duration**: 2-4 seconds

### Agent 2: Fraud Detection Agent
- **Purpose**: Screens claim for fraud indicators
- **Input**: Claim details from intake
- **Output**: Fraud risk score (0-100), risk level, investigation flag
- **Model**: FraudAssessment
- **Typical Duration**: 2-3 seconds

### Agent 3: Claims Adjuster Agent
- **Purpose**: Investigates and makes settlement decision
- **Input**: Claim details + fraud assessment
- **Output**: Decision (APPROVE/DENY/INVESTIGATE), settlement amount
- **Model**: ClaimSettlement
- **Typical Duration**: 3-5 seconds

### Agent 4: Billing & Payment Agent (conditional)
- **Purpose**: Processes payment for approved claims
- **Input**: Settlement decision and amount
- **Output**: Payment ID, payment date, confirmation
- **Model**: PaymentConfirmation
- **Typical Duration**: 1-2 seconds
- **Condition**: Only runs if claim is APPROVE or PARTIAL_APPROVE

**Total Execution Time**: 8-14 seconds

## Quote Generation Workflow

When you call `POST /api/quotes/generate`, the following agents execute:

### Agent 1: Lead & Quote Agent
- **Purpose**: Generates initial insurance quote
- **Input**: Customer profile, coverage type, amount
- **Output**: Quote amount, risk classification
- **Model**: Quote
- **Typical Duration**: 2-4 seconds

### Agent 2: Fraud Detection Agent
- **Purpose**: Screens application for fraud signals
- **Input**: Customer profile + quote
- **Output**: Fraud risk score, risk level
- **Model**: FraudAssessment
- **Typical Duration**: 2-3 seconds

### Agent 3: Underwriting Agent
- **Purpose**: Assesses risk and makes accept/decline decision
- **Input**: Quote + fraud assessment
- **Output**: Decision (APPROVE/DECLINE/REFER), risk tier, risk score
- **Model**: UnderwritingDecision
- **Typical Duration**: 3-5 seconds

### Agent 4: Pricing Agent (conditional)
- **Purpose**: Calculates final premium with discounts
- **Input**: Risk tier, base premium
- **Output**: Final annual/monthly premium, discounts
- **Model**: PricingDecision
- **Typical Duration**: 2-3 seconds
- **Condition**: Only runs if underwriting approves

### Agent 5: Policy Administration Agent (conditional)
- **Purpose**: Issues policy document
- **Input**: Final premium, coverage details
- **Output**: Policy number, effective/expiration dates
- **Model**: PolicyDocument
- **Typical Duration**: 2-3 seconds
- **Condition**: Only runs if underwriting approves

### Agent 6: Billing Agent (conditional)
- **Purpose**: Generates first invoice
- **Input**: Policy number, premium
- **Output**: Invoice number, amount due, due date
- **Model**: Invoice
- **Typical Duration**: 1-2 seconds
- **Condition**: Only runs if underwriting approves

**Total Execution Time**: 12-20 seconds (if approved), 7-12 seconds (if declined)

## API Endpoints

### Process Claim
```powershell
$claim = @{
    description = "Single vehicle accident - hit guardrail on icy road"
    policy_number = "POL-2024-0001"
    customer_name = "Alice Johnson"
    estimated_amount = 4500
} | ConvertTo-Json

$response = Invoke-RestMethod -Method Post `
    -Uri "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/claims/process" `
    -ContentType "application/json" `
    -Body $claim

# Response includes workflow_id
$workflowId = $response.workflow_id  # e.g., CLM-20231118120000
```

### Get Workflow Execution Steps
```powershell
# Get detailed agent execution history
$steps = Invoke-RestMethod -Method Get `
    -Uri "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/workflows/$workflowId/steps"

# Display agent execution
$steps.steps | ForEach-Object {
    Write-Host "Step $($_.step_number): $($_.agent_name)"
    Write-Host "  Status: $($_.status)"
    Write-Host "  Duration: $($_.duration_ms)ms"
    Write-Host "  Output: $($_.output_data | ConvertTo-Json -Depth 3)"
}
```

### Get Workflow Summary
```powershell
# Get overall workflow execution summary
$workflow = Invoke-RestMethod -Method Get `
    -Uri "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/workflows/$workflowId"

Write-Host "Workflow: $($workflow.workflow_name)"
Write-Host "Status: $($workflow.status)"
Write-Host "Created: $($workflow.created_at)"
Write-Host "Completed: $($workflow.completed_at)"
```

## Cosmos DB Data Model

### workflow_executions Container
**Partition Key**: `/workflow_name`

```json
{
    "id": "CLM-20231118120000",
    "workflow_id": "CLM-20231118120000",
    "workflow_name": "claims_processing",
    "workflow_type": "claim",
    "status": "completed",
    "input_data": { ... },
    "output_data": { ... },
    "created_at": "2023-11-18T12:00:00.000Z",
    "updated_at": "2023-11-18T12:00:14.000Z",
    "completed_at": "2023-11-18T12:00:14.000Z"
}
```

### workflow_steps Container
**Partition Key**: `/execution_id`

```json
{
    "id": "CLM-20231118120000-step-1",
    "execution_id": "CLM-20231118120000",
    "step_number": 1,
    "agent_name": "Claims Intake Agent",
    "agent_type": "intake",
    "status": "completed",
    "input_summary": "Single vehicle accident...",
    "output_data": {
        "claim_number": "CLM-2024-1234",
        "claim_type": "Auto",
        "severity": "Moderate",
        "routing_decision": "Standard"
    },
    "started_at": "2023-11-18T12:00:00.000Z",
    "completed_at": "2023-11-18T12:00:03.500Z",
    "duration_ms": 3500
}
```

## Querying Agent Execution in Cosmos DB

### Find All Steps for a Workflow
```sql
SELECT * FROM c 
WHERE c.execution_id = "CLM-20231118120000" 
ORDER BY c.step_number ASC
```

### Find Failed Agent Executions
```sql
SELECT c.execution_id, c.agent_name, c.output_data.error
FROM c 
WHERE c.status = "failed"
ORDER BY c.started_at DESC
```

### Calculate Average Agent Execution Time
```sql
SELECT c.agent_name, AVG(c.duration_ms) as avg_duration_ms
FROM c 
WHERE c.status = "completed"
GROUP BY c.agent_name
```

### Find Fraud Detection High Risk Cases
```sql
SELECT c.execution_id, c.output_data.fraud_risk_score
FROM c 
WHERE c.agent_type = "fraud_detection" 
  AND c.output_data.fraud_risk_score > 60
ORDER BY c.output_data.fraud_risk_score DESC
```

## Testing

Run the test script to verify agent execution:

```powershell
python test_agent_execution.py
```

This will:
1. Execute a test claims workflow
2. Execute a test quote workflow
3. Verify steps are saved to Cosmos DB
4. Display agent execution details

## Performance Considerations

- **Parallel Execution**: Agents run sequentially to maintain decision flow
- **Caching**: Consider caching customer/policy lookups
- **Async Operations**: All agent calls use async/await for non-blocking execution
- **Error Handling**: Failed steps are logged; workflow continues where possible
- **Timeouts**: Each agent has implicit timeout from Azure OpenAI

## Monitoring & Observability

### Key Metrics to Monitor
- **Workflow Success Rate**: % of workflows that complete successfully
- **Agent Execution Times**: Duration per agent type
- **Fraud Detection Rate**: % of claims flagged for investigation
- **Approval Rate**: % of claims/quotes approved
- **Error Rate**: Failed agent executions per hour

### Azure Portal Views
1. **Cosmos DB Data Explorer**: 
   - Browse workflow_executions and workflow_steps containers
   - Run SQL queries for analytics

2. **Container App Logs**:
   - View real-time API logs
   - Search for specific workflow IDs

3. **Application Insights** (if configured):
   - Custom dashboards for agent performance
   - Alerts on high error rates

## Security & Compliance

- **Audit Trail**: Every agent decision is permanently stored
- **Data Retention**: Configure TTL on workflow_steps for compliance
- **Access Control**: Cosmos DB RBAC ensures only authorized access
- **Sensitive Data**: Consider PII redaction in logged outputs

## Troubleshooting

### "Workflow execution not found"
- Check workflow_id format (e.g., CLM-20231118120000)
- Verify workflow was created (check workflow_executions container)

### "No workflow steps found"
- Check if workflow completed successfully
- Verify workflow_steps container exists
- Check partition key (execution_id) is correct

### "Agent execution taking too long"
- Check Azure OpenAI service limits
- Verify network connectivity to OpenAI
- Review agent prompt complexity

### "Workflow failed with error"
- Check workflow execution record for error details
- Review failed step in workflow_steps container
- Check API logs for stack traces

## Next Steps

1. **Set up monitoring dashboards** in Azure Portal
2. **Configure alerts** for failed workflows
3. **Implement data retention policies** for workflow history
4. **Integrate with Application Insights** for advanced analytics
5. **Add custom business metrics** based on agent outputs

## Related Documentation

- [API Testing Guide](API_TESTING_GUIDE.md)
- [Architecture Overview](ARCHITECTURE_OVERVIEW.md)
- [Deployment Guide](DEPLOYMENT_GUIDE.md)

