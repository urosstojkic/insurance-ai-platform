# REST API Test Commands

## Test Claims Processing Workflow

```powershell
# Test 1: Simple claim
curl.exe -X POST http://localhost:8000/api/claims/process `
  -H "Content-Type: application/json" `
  -d '{\"description\": \"Minor fender bender in parking lot. Rear bumper damaged.\", \"policy_number\": \"POL-2024-001234\", \"customer_name\": \"John Smith\"}'

# Test 2: More complex claim
curl.exe -X POST http://localhost:8000/api/claims/process `
  -H "Content-Type: application/json" `
  -d '{\"description\": \"Car accident on highway. Front-end collision, airbags deployed. Estimated damage $8000.\", \"policy_number\": \"POL-2024-005678\", \"customer_name\": \"Alice Johnson\", \"estimated_amount\": 8000}'
```

## Test New Business / Quote Workflow

```powershell
# Test 1: Standard applicant
curl.exe -X POST http://localhost:8000/api/quotes/generate `
  -H "Content-Type: application/json" `
  -d '{\"customer_info\": {\"name\": \"Bob Williams\", \"age\": 35, \"credit_score\": 720, \"occupation\": \"Software Engineer\"}, \"coverage_type\": \"Auto\", \"coverage_amount\": 100000}'

# Test 2: High-value coverage
curl.exe -X POST http://localhost:8000/api/quotes/generate `
  -H "Content-Type: application/json" `
  -d '{\"customer_info\": {\"name\": \"Sarah Martinez\", \"age\": 42, \"credit_score\": 780, \"occupation\": \"Doctor\", \"years_experience\": 15}, \"coverage_type\": \"Home\", \"coverage_amount\": 500000}'
```

## Expected Response Format

### Claims Workflow Response
```json
{
  "workflow_id": "CLM-20241123-120000",
  "status": "completed",
  "message": "Claim processed: APPROVE",
  "result": {
    "intake": {
      "claim_number": "CLM-2024-0001",
      "claim_type": "Auto",
      "severity": "Moderate",
      "routing_decision": "Standard"
    },
    "fraud_assessment": {
      "fraud_risk_score": 15,
      "risk_level": "Low",
      "investigation_required": false
    },
    "settlement": {
      "decision": "APPROVE",
      "settlement_amount": "$2000.00",
      "payment_method": "ACH"
    },
    "payment": {
      "payment_id": "PAY-2024-00001",
      "amount_paid": "$2000.00",
      "status": "Paid in Full"
    },
    "status": "completed",
    "total_steps": 4
  },
  "timestamp": "2024-11-23T12:00:00.000Z"
}
```

### Quote Workflow Response
```json
{
  "workflow_id": "QTE-20241123-120000",
  "status": "completed",
  "message": "Policy successfully issued for Bob Williams",
  "result": {
    "quote": {
      "quote_id": "QTE-2024-00001",
      "coverage_type": "Auto",
      "annual_premium": "$1200.00",
      "risk_classification": "Standard"
    },
    "fraud_assessment": {
      "fraud_risk_score": 10,
      "risk_level": "Low"
    },
    "underwriting": {
      "decision": "APPROVE",
      "risk_tier": "Low",
      "risk_score": 25
    },
    "pricing": {
      "base_premium": "$1200.00",
      "final_annual_premium": "$1140.00",
      "discount_percentage": 5
    },
    "policy": {
      "policy_number": "POL-2024-00001",
      "effective_date": "2024-12-01",
      "expiration_date": "2025-12-01"
    },
    "invoice": {
      "invoice_number": "INV-2024-00001",
      "amount_due": "$1140.00",
      "due_date": "2024-12-21"
    },
    "status": "completed",
    "total_steps": 6
  },
  "timestamp": "2024-11-23T12:00:00.000Z"
}
```

## Other Useful Endpoints

### Health Check
```powershell
curl.exe http://localhost:8000/health
```

### API Documentation
```powershell
# Open in browser
start http://localhost:8000/api/docs
```

### Get Workflow Status
```powershell
# Replace {workflow_id} with actual ID from response
curl.exe http://localhost:8000/api/workflows/{workflow_id}
```

### Get Workflow Steps
```powershell
# See detailed agent execution steps
curl.exe http://localhost:8000/api/workflows/{workflow_id}/steps
```

## Tips

1. **Watch the logs**: Terminal should show detailed logging:
   ```
   INFO: Calling AI Foundry agent: frontier-claims-intake (message length: 245 chars)
   INFO: AI Foundry agent frontier-claims-intake responded successfully
   ```

2. **Check Cosmos DB**: If configured, data should be written to:
   - `claims` container
   - `policies` container
   - `workflow_executions` container
   - `workflow_steps` container

3. **Execution time**: Expect 20-60 seconds per workflow (AI Foundry calls take time)

4. **Pretty print**: Add this to format JSON responses:
   ```powershell
   curl.exe http://localhost:8000/api/claims/process ... | ConvertFrom-Json | ConvertTo-Json -Depth 10
   ```
