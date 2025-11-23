# Azure Deployment with AI Foundry Integration

## Overview

The Azure-deployed APIs now use AI Foundry published agents instead of local agent execution. This provides centralized agent management while maintaining full Cosmos DB integration and API functionality.

## What Changed

### Files Created

1. **`src/api/foundry_client.py`** (145 lines)
   - `FoundryAgentClient` class for REST API calls to AI Foundry
   - `extract_json_from_text()` helper for parsing agent responses
   - Azure AD authentication using `ChainedTokenCredential`
   - Comprehensive logging for debugging

2. **`src/api/foundry_agents.py`** (388 lines)
   - 8 agent wrapper functions:
     * **Claims**: `claims_intake_foundry()`, `fraud_detection_foundry()`, `claims_adjuster_foundry()`, `billing_payment_foundry()`
     * **New Business**: `quote_agent_foundry()`, `underwriting_agent_foundry()`, `pricing_agent_foundry()`, `policy_admin_foundry()`, `billing_agent_foundry()`
   - All detailed prompts and JSON schemas preserved from working workflows
   - Each function accepts `FoundryAgentClient` instance

### Files Modified

3. **`src/api/app.py`**
   - ✅ Added AI Foundry imports (Azure identity, foundry client, foundry agents)
   - ✅ Removed local workflow imports (`frontier_insurance.workflow_claims`, `frontier_insurance.workflow_newbusiness`)
   - ✅ Added module-level `ai_foundry_credential` using `ChainedTokenCredential`
   - ✅ Replaced `execute_claims_workflow()` - now uses AI Foundry agents
   - ✅ Replaced `execute_quote_workflow()` - now uses AI Foundry agents
   - ✅ All Cosmos DB integration unchanged
   - ✅ All workflow step tracking unchanged
   - ✅ All API endpoint signatures unchanged

## Architecture

```
┌─────────────────────────────────────────────┐
│   Azure Deployment (westus2)                │
│                                              │
│  ┌──────────────────────────────────────┐  │
│  │  FastAPI (src/api/app.py)            │  │
│  │  - POST /api/claims/process          │  │
│  │  - POST /api/quotes/generate         │  │
│  └──────────┬───────────────────────────┘  │
│             │                                │
│             │ calls                          │
│             ▼                                │
│  ┌──────────────────────────────────────┐  │
│  │  FoundryAgentClient                  │  │
│  │  (foundry_client.py)                 │  │
│  │  - Azure AD Auth                     │  │
│  │  - REST API calls                    │  │
│  └──────────┬───────────────────────────┘  │
│             │                                │
│             │ HTTP                           │
│             ▼                                │
│  ┌──────────────────────────────────────┐  │
│  │  Foundry Agent Functions             │  │
│  │  (foundry_agents.py)                 │  │
│  │  - 8 agent wrappers                  │  │
│  │  - Detailed prompts                  │  │
│  └──────────┬───────────────────────────┘  │
│             │                                │
└─────────────┼────────────────────────────────┘
              │
              │ HTTPS REST API
              │
              ▼
┌─────────────────────────────────────────────┐
│   AI Foundry (Sweden)                        │
│                                              │
│  ┌──────────────────────────────────────┐  │
│  │  Published Agents (v1)               │  │
│  │  - frontier-claims-intake            │  │
│  │  - frontier-fraud-detection          │  │
│  │  - frontier-claims-adjuster          │  │
│  │  - frontier-billing                  │  │
│  │  - frontier-quote-agent              │  │
│  │  - frontier-underwriting             │  │
│  │  - frontier-pricing                  │  │
│  │  - frontier-policy-admin             │  │
│  └──────────────────────────────────────┘  │
│                                              │
└─────────────────────────────────────────────┘
              │
              │ writes to
              ▼
┌─────────────────────────────────────────────┐
│   Cosmos DB (westus2)                        │
│  - claims                                    │
│  - policies                                  │
│  - customers                                 │
│  - applications                              │
│  - workflow_executions                       │
│  - workflow_steps                            │
└─────────────────────────────────────────────┘
```

## Authentication

### Current Implementation (Same as Workflows)

Uses `ChainedTokenCredential(AzureCliCredential(), AzureDeveloperCliCredential())`:

```python
# AI Foundry authentication
ai_foundry_credential = ChainedTokenCredential(
    AzureCliCredential(),
    AzureDeveloperCliCredential()
)
```

**Scope**: `https://ai.azure.com/.default`

### Local Development

Works with `az login`:
```bash
az login
# Test API locally
python src/api/app.py
```

### Azure Deployment (Next Step)

For production deployment, you'll need to configure **Managed Identity**:

1. **Option A: System-Assigned Managed Identity** (Recommended - Simpler)
   - Enable on Container App or Function App
   - Automatically authenticates with Azure services
   - No credential management needed

2. **Option B: User-Assigned Managed Identity** (More Control)
   - Create separate managed identity resource
   - Assign to Container App or Function App
   - Reusable across multiple resources

## Environment Configuration

### Required Environment Variable

```bash
AI_FOUNDRY_BASE_URL=https://uros-ai-foundry-demo-resource.services.ai.azure.com/api/projects/uros-ai-foundry-demo
```

### Where to Set

1. **Local Development**: `.env` file (root directory)
2. **Azure Container Apps**: Environment variables in Bicep template
3. **Azure Functions**: App Settings in Bicep template
4. **Azure App Service**: Configuration in Bicep template

## What Stayed the Same

✅ **No Changes to**:
- Cosmos DB integration
- Workflow step tracking
- API endpoint URLs
- Request/response models
- Error handling
- Pydantic data models
- Database schemas

✅ **Backwards Compatible**:
- API consumers see no difference
- Same JSON responses
- Same workflow execution patterns
- Same Cosmos DB structure

## Testing Checklist

### Local Testing (Before Deployment)

1. **Verify environment**:
   ```bash
   # Ensure AI_FOUNDRY_BASE_URL is set
   echo $env:AI_FOUNDRY_BASE_URL
   
   # Ensure authenticated
   az account show
   ```

2. **Test claims workflow**:
   ```bash
   curl -X POST http://localhost:8000/api/claims/process \
     -H "Content-Type: application/json" \
     -d '{
       "description": "Car accident on highway",
       "policy_number": "POL-2024-001",
       "customer_name": "John Doe"
     }'
   ```

3. **Test new business workflow**:
   ```bash
   curl -X POST http://localhost:8000/api/quotes/generate \
     -H "Content-Type: application/json" \
     -d '{
       "customer_info": {"name": "Alice Johnson", "age": 35, "credit_score": 750},
       "coverage_type": "Auto",
       "coverage_amount": 100000
     }'
   ```

4. **Check logs**:
   - Look for `(AI Foundry)` in step logs
   - Verify agent calls succeed
   - Check Cosmos DB writes

### After Azure Deployment

1. **Verify managed identity configured**
2. **Check environment variable set**: `AI_FOUNDRY_BASE_URL`
3. **Test API endpoints** (same curl commands, different URL)
4. **Verify Cosmos DB integration** working
5. **Check Application Insights** for errors
6. **Monitor execution times** (may be slower due to cross-region calls)

## Performance Considerations

### Cross-Region Latency

- **AI Foundry**: Sweden region
- **Azure Resources**: westus2 (per your preference)
- **Expected Latency**: Additional 100-200ms per agent call
- **Total Workflow Time**:
  - Claims: ~20-40s → ~25-45s
  - New Business: ~40-60s → ~45-65s

### Optimization Opportunities (Future)

- Request batching (not implemented yet)
- Response caching (not implemented yet)
- Circuit breaker pattern (not implemented yet)

## Debugging

### Logging Added

Each agent call logs:
```
INFO: Calling AI Foundry agent: frontier-claims-intake (message length: 245 chars)
INFO: AI Foundry agent frontier-claims-intake responded successfully (response length: 432 chars)
```

Errors log:
```
ERROR: AI Foundry API Error - Agent: frontier-claims-intake, Status: 401, Response: ...
```

### Troubleshooting

**Issue**: `AI_FOUNDRY_BASE_URL environment variable not set`
- **Fix**: Add to `.env` or Azure configuration

**Issue**: `401 Unauthorized`
- **Fix Local**: Run `az login`
- **Fix Azure**: Configure managed identity and grant permissions

**Issue**: `Could not extract JSON from response`
- **Fix**: Check agent response format, verify prompts
- **Debug**: Enable detailed logging in `foundry_client.py`

**Issue**: Agent timeout
- **Fix**: Increase `timeout` in `FoundryAgentClient.__init__()` (currently 120s)

## Next Steps

### Immediate (You)

1. ✅ Code changes complete
2. 🔲 Test locally with `az login`
3. 🔲 Verify both workflows work
4. 🔲 Check Cosmos DB integration

### Infrastructure Updates (Future)

1. **Update Bicep templates**:
   - Add `AI_FOUNDRY_BASE_URL` to environment variables
   - Configure managed identity
   - Grant AI Foundry access to managed identity

2. **Deploy to Azure**:
   ```bash
   cd infrastructure
   ./deploy.sh dev westus2 frontier
   ```

3. **Configure Managed Identity Access**:
   - Azure Portal → AI Foundry project → Access control (IAM)
   - Add role assignment: "Cognitive Services User" or "Cognitive Services OpenAI User"
   - Assign to managed identity from Container App/Function App

4. **Test production deployment**

## Migration Path

### Phase 1: ✅ COMPLETE
- Created foundry client and agent wrappers
- Updated API to use AI Foundry agents
- Maintained Cosmos DB integration

### Phase 2: 🔲 LOCAL TESTING
- Test workflows locally
- Verify end-to-end functionality
- Validate Cosmos DB writes

### Phase 3: 🔲 INFRASTRUCTURE
- Update Bicep templates
- Configure managed identity
- Set environment variables

### Phase 4: 🔲 DEPLOYMENT
- Deploy to Azure
- Configure access permissions
- Monitor and validate

## Rollback Plan

If issues arise, you can temporarily revert by:

1. Restore original imports in `src/api/app.py`:
   ```python
   from frontier_insurance.workflow_claims import (
       claims_intake_agent,
       fraud_detection_agent,
       ...
   )
   ```

2. Revert `execute_claims_workflow()` and `execute_quote_workflow()` functions

3. Keep foundry files for future use

## Questions?

- Authentication working? Check `az account show`
- Agent calls failing? Check logs for detailed error messages
- Cosmos DB not updating? Verify workflow step tracking still works
- Need more debugging? Add more logging to `foundry_client.py`
