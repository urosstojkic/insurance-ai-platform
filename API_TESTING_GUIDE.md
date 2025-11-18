# Frontier Insurance API - Testing Guide

## 🌐 API Base URL

**Production:** `https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io`

**Interactive Docs:** https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/docs

## 📋 Test Scenarios

### 1. Health Check (Simple)

```powershell
curl https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-11-11T13:30:00.000Z",
  "environment": "production"
}
```

---

### 2. Process Simple Claim (Fast Track)

**Scenario:** Minor accident, should be approved quickly

```powershell
$claim1 = @{
    description = "Minor fender bender in parking lot - small dent on rear bumper"
    estimated_amount = 1200
    policy_number = "POL-2024-0001"
    customer_name = "Alice Johnson"
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "https://frontier-app-dev.kinddesert-c0d8cd40.westus2.azurecontainerapps.io/api/claims/process" `
  -ContentType "application/json" `
  -Body $claim1
```

**Expected Outcome:**
- Status: "processing"
- Claim number assigned
- Should route to Fast Track
- Low fraud score
- Likely approved

---

### 3. Process Suspicious Claim (Fraud Review)

**Scenario:** High-value claim shortly after policy start

```powershell
$claim2 = @{
    description = "Total loss - vehicle stolen 3 days after policy effective date"
    estimated_amount = 85000
    policy_number = "POL-2024-0005"
    customer_name = "James Wilson"
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/claims/process" `
  -ContentType "application/json" `
  -Body $claim2
```

**Expected Outcome:**
- Status: "processing"
- Claim number assigned
- Should route to Fraud Review
- High fraud score (timing + amount)
- Requires investigation

---

### 4. Process Weather-Related Claim

**Scenario:** Storm damage claim

```powershell
$claim3 = @{
    description = "Hail damage during severe thunderstorm - multiple dents on hood and roof, cracked windshield"
    estimated_amount = 6800
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/claims/process" `
  -ContentType "application/json" `
  -Body $claim3
```

**Expected Outcome:**
- Status: "processing"
- Should route to Standard processing
- Medium fraud score (weather events are verifiable)
- Likely approved

---

### 5. Generate Quote - Good Risk Customer

**Scenario:** Preferred customer profile

```powershell
$quote1 = @{
    customer_info = @{
        name = "Sarah Miller"
        age = 42
        credit_score = 780
        prior_claims_count = 0
        years_licensed = 24
        occupation = "Engineer"
    }
    coverage_type = "Auto"
    coverage_amount = 100000
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/quotes/generate" `
  -ContentType "application/json" `
  -Body $quote1
```

**Expected Outcome:**
- Status: "completed"
- Quote number assigned
- Low risk classification
- Premium discounts applied
- Should be approved

---

### 6. Generate Quote - High Risk Customer

**Scenario:** Higher risk profile

```powershell
$quote2 = @{
    customer_info = @{
        name = "Mike Thompson"
        age = 22
        credit_score = 620
        prior_claims_count = 3
        years_licensed = 4
        occupation = "Delivery Driver"
    }
    coverage_type = "Auto"
    coverage_amount = 50000
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/quotes/generate" `
  -ContentType "application/json" `
  -Body $quote2
```

**Expected Outcome:**
- Status: "pending_review"
- Quote number assigned
- High risk classification
- Higher premium
- May require underwriting review

---

### 7. Copilot Studio Action - Process Claim

**Scenario:** Generic action endpoint for Copilot integration

```powershell
$copilotClaim = @{
    action = "process_claim"
    parameters = @{
        description = "Windshield crack from road debris"
        estimated_amount = 450
    }
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/copilot/action" `
  -ContentType "application/json" `
  -Body $copilotClaim
```

---

### 8. Copilot Studio Action - Generate Quote

```powershell
$copilotQuote = @{
    action = "generate_quote"
    parameters = @{
        customer_info = @{
            name = "Jennifer Lee"
            age = 35
            credit_score = 720
            prior_claims_count = 1
        }
        coverage_type = "Home"
        coverage_amount = 300000
    }
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/copilot/action" `
  -ContentType "application/json" `
  -Body $copilotQuote
```

---

### 9. Check Claim Status (Future Feature)

```powershell
Invoke-RestMethod -Method Get `
  -Uri "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/claims/CLM-20251111133045"
```

**Note:** This endpoint is planned but not yet implemented.

---

## 🧪 Using cURL (Alternative)

### Simple Claim

```bash
curl -X POST https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/claims/process \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Minor fender bender in parking lot",
    "estimated_amount": 1200
  }'
```

### Quote Request

```bash
curl -X POST https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/quotes/generate \
  -H "Content-Type: application/json" \
  -d '{
    "customer_info": {
      "name": "John Doe",
      "age": 35,
      "credit_score": 720,
      "prior_claims_count": 0
    },
    "coverage_type": "Auto",
    "coverage_amount": 50000
  }'
```

---

## 📊 Response Fields Explained

### Workflow Response

```json
{
  "workflow_id": "CLM-20251111133045",      // Unique identifier for tracking
  "status": "processing",                    // Current workflow state
  "message": "Claim submitted successfully", // Human-readable message
  "result": {                                // Workflow-specific data
    "claim_number": "CLM-20251111133045",
    "status": "processing",
    "estimated_completion": "2-3 business days"
  },
  "timestamp": "2025-11-11T13:30:45.000Z"   // UTC timestamp
}
```

### Possible Status Values

- **processing**: Workflow is running
- **completed**: Workflow finished successfully
- **failed**: Workflow encountered an error
- **pending_review**: Requires manual review

---

## 🔍 Testing Tips

### 1. Test Different Claim Amounts

Try claims at different thresholds to trigger routing logic:
- **< $5,000**: Fast Track
- **$5,000 - $25,000**: Standard
- **> $25,000**: Complex
- **High amount + suspicious**: Fraud Review

### 2. Test Fraud Indicators

Combine these factors to increase fraud score:
- Recent policy start date
- High claim amount
- Multiple claims in short period
- Inconsistent information

### 3. Test Risk Profiles

Vary customer attributes:
- **Age**: Young drivers (< 25) are higher risk
- **Credit Score**: < 650 is higher risk
- **Prior Claims**: > 2 claims is higher risk
- **Occupation**: Some occupations get discounts

### 4. Check Response Times

```powershell
Measure-Command {
    Invoke-RestMethod -Method Get -Uri "https://frontier-app-dev.../health"
}
```

Target: < 500ms for health check, < 3s for workflow submission

---

## 🐛 Troubleshooting

### Error: Connection Timeout

**Cause:** Container App may be scaling up (cold start)

**Solution:** Wait 10-15 seconds and retry

### Error: 500 Internal Server Error

**Cause:** Application error or missing configuration

**Solution:** Check logs:
```powershell
az containerapp logs show `
  --name frontier-app-dev `
  --resource-group frontier-insurance-dev-rg `
  --tail 50
```

### Error: 422 Validation Error

**Cause:** Invalid request body format

**Solution:** Verify JSON structure matches the request model

Example error response:
```json
{
  "detail": [
    {
      "loc": ["body", "estimated_amount"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

---

## 📈 Performance Benchmarks

### Expected Response Times

| Endpoint | Target | Actual (p95) |
|----------|--------|--------------|
| `/health` | < 100ms | TBD |
| `/api/claims/process` | < 2s | TBD |
| `/api/quotes/generate` | < 2s | TBD |
| `/api/copilot/action` | < 3s | TBD |

### Load Testing

```powershell
# Install Artillery (load testing tool)
npm install -g artillery

# Run load test
artillery quick --count 10 --num 5 `
  https://frontier-app-dev.kinddesert-c0d8cd40.westus2.azurecontainerapps.io/health
```

---

## 🔗 Integration Examples

### Power Automate

1. Add **HTTP** action
2. Set Method: **POST**
3. Set URI: `https://frontier-app-dev.../api/claims/process`
4. Set Headers: `Content-Type: application/json`
5. Set Body: Dynamic content from trigger

### Postman Collection

Import this collection to test all endpoints:

1. Open Postman
2. Import > Link
3. Use: `https://frontier-app-dev.../api/openapi.json`
4. Collection will be auto-generated

### Azure Logic Apps

1. Add **HTTP** action
2. Configure same as Power Automate
3. Use **Parse JSON** to handle response
4. Add conditional logic based on `status` field

---

## 📝 Notes

- All timestamps are in UTC
- Currently returns mock responses (workflow execution to be implemented)
- Claims are not persisted yet (in-memory only)
- Authentication/authorization not yet implemented
- Rate limiting not yet configured

---

**Last Updated:** November 11, 2025  
**API Version:** 1.0.0  
**Environment:** Development
