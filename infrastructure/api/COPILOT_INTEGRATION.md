# Copilot Integration for Frontier Insurance

## Overview
This document describes how to integrate Frontier Insurance workflows with Microsoft 365 Copilot and Copilot Studio, enabling users to trigger insurance workflows through natural language conversations.

## Architecture

```
┌────────────────────────────────────────────────────────────┐
│                    User / Business User                     │
└──────────────────────┬─────────────────────────────────────┘
                       │ Natural Language
                       ▼
┌────────────────────────────────────────────────────────────┐
│              M365 Copilot / Copilot Studio                  │
│  "Process a new auto insurance application for Alice"      │
│  "Check the status of claim CLM-2025-001234"               │
│  "Generate a quote for home insurance"                     │
└──────────────────────┬─────────────────────────────────────┘
                       │ API Call
                       ▼
┌────────────────────────────────────────────────────────────┐
│              Azure API Management (Optional)                │
│  • Authentication (OAuth 2.0 / Azure AD)                   │
│  • Rate limiting                                           │
│  • Request validation                                      │
└──────────────────────┬─────────────────────────────────────┘
                       │ HTTPS
                       ▼
┌────────────────────────────────────────────────────────────┐
│                   Azure Functions                           │
│  ┌──────────────────────────────────────────────────────┐ │
│  │ POST /api/new-business                               │ │
│  │ POST /api/claims                                     │ │
│  │ GET  /api/policies/{policy_number}                   │ │
│  │ GET  /api/claims/{claim_number}/status               │ │
│  │ POST /api/quotes                                     │ │
│  └──────────────────────────────────────────────────────┘ │
└──────────────────────┬─────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────┐
│            Frontier Insurance AI Agents                     │
│  • New Business Workflow                                   │
│  • Claims Processing Workflow                              │
│  • Policy Management                                       │
└────────────────────────────────────────────────────────────┘
```

## API Endpoints

### 1. New Business Workflow

**Endpoint**: `POST /api/new-business`

**Description**: Process a new insurance application from quote to policy issuance

**Request**:
```json
{
  "customer_name": "Alice Johnson",
  "coverage_type": "Auto",
  "coverage_amount": 100000,
  "deductible": 1000
}
```

**Response**:
```json
{
  "success": true,
  "policy_number": "POL-2025-001234",
  "decision": "APPROVE",
  "risk_tier": "Low",
  "annual_premium": 1500,
  "monthly_premium": 135,
  "effective_date": "2025-01-01",
  "message": "Policy successfully issued for Alice Johnson",
  "workflow_execution_id": "exec-uuid-here",
  "details": {
    "quote_id": "QTE-2025-001234",
    "fraud_score": 15,
    "discounts_applied": ["claim-free", "good-credit"],
    "discount_percentage": 25
  }
}
```

**Copilot Prompt Examples**:
- "Create a new auto insurance policy for Alice Johnson with $100,000 coverage"
- "Process an insurance application for John Smith"
- "Generate a home insurance quote with $500,000 coverage"

---

### 2. Claims Processing

**Endpoint**: `POST /api/claims`

**Description**: Process an insurance claim from FNOL to settlement

**Request**:
```json
{
  "policy_number": "POL-2025-001234",
  "claim_description": "Rear-end collision at stoplight, minor bumper damage",
  "incident_date": "2024-11-10",
  "estimated_damage": 3500
}
```

**Response**:
```json
{
  "success": true,
  "claim_number": "CLM-2025-001234",
  "decision": "APPROVE",
  "settlement_amount": 2500,
  "deductible_applied": 1000,
  "payment_timeline": "3-5 business days",
  "message": "Claim approved and payment scheduled",
  "workflow_execution_id": "exec-uuid-here",
  "details": {
    "fraud_score": 20,
    "severity": "Minor",
    "routing": "Fast Track"
  }
}
```

**Copilot Prompt Examples**:
- "File a claim for policy POL-2025-001234: minor accident with rear bumper damage"
- "Process a claim: my car was damaged in parking lot"
- "Submit a home insurance claim for water damage"

---

### 3. Quote Generation

**Endpoint**: `POST /api/quotes`

**Description**: Generate an insurance quote without creating a policy

**Request**:
```json
{
  "customer_name": "Bob Smith",
  "coverage_type": "Home",
  "coverage_amount": 500000,
  "property_address": "123 Oak Ave, Portland, OR"
}
```

**Response**:
```json
{
  "success": true,
  "quote_id": "QTE-2025-001235",
  "annual_premium": 2400,
  "monthly_premium": 220,
  "risk_classification": "Standard",
  "coverage_details": [
    "Dwelling: $500,000",
    "Personal Property: $250,000",
    "Liability: $500,000"
  ],
  "quote_expiration_date": "2025-02-10",
  "next_steps": "Accept quote to start application process"
}
```

**Copilot Prompt Examples**:
- "Get a quote for home insurance, $500,000 coverage"
- "How much would auto insurance cost for Alice Johnson?"
- "Quote me for life insurance with $1M coverage"

---

### 4. Policy Lookup

**Endpoint**: `GET /api/policies/{policy_number}`

**Description**: Retrieve policy details and status

**Response**:
```json
{
  "success": true,
  "policy_number": "POL-2025-001234",
  "customer_name": "Alice Johnson",
  "coverage_type": "Auto",
  "coverage_amount": 100000,
  "annual_premium": 1500,
  "status": "Active",
  "effective_date": "2025-01-01",
  "expiration_date": "2026-01-01",
  "next_payment_due": "2025-02-01"
}
```

**Copilot Prompt Examples**:
- "Show me details for policy POL-2025-001234"
- "What's the status of my policy?"
- "When does my insurance expire?"

---

### 5. Claim Status

**Endpoint**: `GET /api/claims/{claim_number}/status`

**Description**: Check claim processing status

**Response**:
```json
{
  "success": true,
  "claim_number": "CLM-2025-001234",
  "status": "Approved",
  "decision": "APPROVE",
  "settlement_amount": 2500,
  "payment_date": "2024-11-18",
  "payment_status": "Processed",
  "message": "Claim settled. Payment issued via ACH."
}
```

**Copilot Prompt Examples**:
- "What's the status of claim CLM-2025-001234?"
- "Has my claim been approved?"
- "When will I receive my claim payment?"

---

## OpenAPI Specification

See [openapi-spec.yaml](./openapi-spec.yaml) for complete API documentation.

## Copilot Studio Setup

### 1. Create Custom Connector

1. Open **Copilot Studio** (https://copilotstudio.microsoft.com)
2. Navigate to **Settings > Custom Connectors**
3. Click **New connector**
4. Choose **Import from OpenAPI**
5. Upload `openapi-spec.yaml`
6. Configure authentication:
   - Type: **OAuth 2.0**
   - Identity Provider: **Azure Active Directory**
   - Client ID: `<your-app-registration-client-id>`
   - Client Secret: `<from-key-vault>`

### 2. Add Actions to Copilot

1. In Copilot Studio, go to **Topics**
2. Create new topic: "Process Insurance Application"
3. Add **Call an action** node
4. Select custom connector: "Frontier Insurance API"
5. Choose action: "Create New Business"
6. Map entities:
   ```
   User says: "Create insurance for Alice Johnson"
   Extract: customer_name = "Alice Johnson"
   Call API with: { "customer_name": customer_name, "coverage_type": "Auto" }
   ```

### 3. Configure Topic Examples

**Topic: Process Insurance Application**
- Trigger phrases:
  - "I need insurance"
  - "Create a new policy"
  - "Apply for coverage"
  - "Get insurance for [customer_name]"

**Topic: File Insurance Claim**
- Trigger phrases:
  - "File a claim"
  - "Report an accident"
  - "Submit claim"
  - "My car was damaged"

**Topic: Get Quote**
- Trigger phrases:
  - "How much does insurance cost"
  - "Get a quote"
  - "Price for insurance"
  - "Estimate premium"

### 4. Test Conversations

```
User: "I need to create auto insurance for Alice Johnson with $100,000 coverage"

Copilot: I'll process that insurance application for you.
         [Calls /api/new-business]
         
         Great news! I've successfully created policy POL-2025-001234 for Alice Johnson.
         - Coverage: Auto, $100,000
         - Annual Premium: $1,500
         - Monthly Premium: $135
         - Status: Active
         - Effective Date: January 1, 2025
         
         The policy has been approved with a Low risk tier and 25% discount applied.
         Would you like me to email the policy documents?
```

## M365 Copilot Integration

### Plugin Manifest

Create `ai-plugin.json`:

```json
{
  "schema_version": "v2",
  "name_for_human": "Frontier Insurance",
  "name_for_model": "frontier_insurance",
  "description_for_human": "Process insurance applications, claims, and quotes",
  "description_for_model": "API for managing insurance workflows including new business applications, claims processing, policy management, and quote generation.",
  "auth": {
    "type": "oauth",
    "authorization_url": "https://login.microsoftonline.com/common/oauth2/v2.0/authorize",
    "token_url": "https://login.microsoftonline.com/common/oauth2/v2.0/token",
    "scope": "api://<app-id>/.default"
  },
  "api": {
    "type": "openapi",
    "url": "https://<function-app>.azurewebsites.net/api/openapi.yaml"
  },
  "logo_url": "https://<storage-account>.blob.core.windows.net/assets/logo.png",
  "contact_email": "support@frontierinsurance.com",
  "legal_info_url": "https://frontierinsurance.com/legal"
}
```

### Register Plugin with M365 Copilot

1. Go to **Microsoft 365 Admin Center**
2. Navigate to **Settings > Integrated apps**
3. Click **Upload custom app**
4. Upload plugin manifest
5. Configure permissions
6. Test with M365 Copilot

### Example M365 Copilot Prompts

**In Teams/Outlook**:
- "@FrontierInsurance create a new auto insurance policy for Alice Johnson"
- "@FrontierInsurance file a claim for policy POL-2025-001234"
- "@FrontierInsurance what's the status of claim CLM-2025-001234"

**In Word**:
- "Generate a policy summary for POL-2025-001234"
- "Create a claims report for all claims filed this month"

## Authentication & Security

### Azure AD App Registration

1. **Register Application**
   ```bash
   az ad app create \
     --display-name "Frontier Insurance API" \
     --web-redirect-uris "https://oauth.pstmn.io/v1/callback" \
     --enable-id-token-issuance true
   ```

2. **Create Service Principal**
   ```bash
   az ad sp create --id <app-id>
   ```

3. **Assign API Permissions**
   - Microsoft Graph: User.Read
   - Custom API: insurance.read, insurance.write

4. **Configure Authentication in Functions**
   ```bash
   az functionapp auth update \
     --name <function-app-name> \
     --resource-group <resource-group> \
     --enabled true \
     --action LoginWithAzureActiveDirectory \
     --aad-client-id <app-id> \
     --aad-client-secret <secret> \
     --aad-tenant-id <tenant-id>
   ```

### API Key (Alternative)

For simpler authentication:

```bash
# Generate API key
API_KEY=$(openssl rand -hex 32)

# Store in Key Vault
az keyvault secret set \
  --vault-name <key-vault> \
  --name "APIKey" \
  --value "$API_KEY"

# Use in requests
curl -H "x-api-key: $API_KEY" \
  https://<function-app>.azurewebsites.net/api/new-business
```

## Rate Limiting

Configure in Azure API Management:

```xml
<policies>
    <inbound>
        <rate-limit-by-key calls="100" renewal-period="60" 
                          counter-key="@(context.Subscription.Id)" />
        <quota-by-key calls="10000" renewal-period="86400" 
                      counter-key="@(context.Subscription.Id)" />
    </inbound>
</policies>
```

## Monitoring & Analytics

### Track API Usage

```kusto
// Application Insights query
requests
| where name startswith "api/"
| summarize count(), avg(duration), max(duration) by name, resultCode
| order by count_ desc
```

### Track Copilot Interactions

```kusto
customEvents
| where name == "CopilotInteraction"
| extend intent = tostring(customDimensions.intent)
| extend success = tostring(customDimensions.success)
| summarize count() by intent, success
```

## Testing

### Using Postman

1. Import OpenAPI spec
2. Configure OAuth 2.0 authentication
3. Test all endpoints

### Using curl

```bash
# Get token
TOKEN=$(curl -X POST \
  "https://login.microsoftonline.com/<tenant>/oauth2/v2.0/token" \
  -d "client_id=<id>&client_secret=<secret>&grant_type=client_credentials&scope=<scope>")

# Call API
curl -X POST https://<function-app>.azurewebsites.net/api/new-business \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"customer_name": "Alice Johnson", "coverage_type": "Auto"}'
```

## Troubleshooting

**Issue**: Copilot can't find the connector
- Verify connector is published and shared
- Check user has necessary permissions

**Issue**: API returns 401 Unauthorized
- Verify Azure AD authentication is configured
- Check token is valid and not expired

**Issue**: Slow response times
- Check Azure Functions are not cold starting
- Consider Premium plan for better performance
- Review agent execution times in Application Insights

## Best Practices

1. **Input Validation**: Validate all inputs before processing
2. **Error Handling**: Return clear error messages
3. **Idempotency**: Use idempotency keys for POST requests
4. **Versioning**: Version your APIs (v1, v2)
5. **Documentation**: Keep OpenAPI spec updated
6. **Testing**: Test with actual Copilot before deploying

## Next Steps

1. ✅ Review API endpoints
2. ✅ Deploy Azure Functions
3. ⏭️ Create OpenAPI specification
4. ⏭️ Set up Copilot Studio connector
5. ⏭️ Test with M365 Copilot
6. ⏭️ Configure monitoring and alerts

---

**Ready to integrate with Microsoft 365 Copilot!**
