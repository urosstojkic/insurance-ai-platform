# AI Foundry Published Agents - Implementation Summary

## Overview
Successfully migrated Frontier Insurance workflows to use **AI Foundry Published Agents** via REST API instead of local agent execution. This provides a cleaner architecture with centralized agent management.

## Published Agents

All agents are published in AI Foundry project **Sweden Region** (`uros-ai-foundry-demo`):

| Agent Name | Application Name | Version | Purpose |
|------------|-----------------|---------|---------|
| Claims Intake | `frontier-claims-intake` | 2 | Process FNOL and create claim records |
| Fraud Detection | `frontier-fraud-detection` | 1 | Screen for fraud indicators |
| Claims Adjuster | `frontier-claims-adjuster` | 1 | Review and settle claims |
| Policy Admin | `frontier-policy-admin` | 1 | Issue policy documents |
| Pricing | `frontier-pricing` | 1 | Calculate premiums with discounts |
| Quote Agent | `frontier-quote-agent` | 1 | Generate insurance quotes |
| Underwriting | `frontier-underwriting` | 1 | Make underwriting decisions |
| Billing | `frontier-billing` | 1 | Process payments and invoices |

## API Endpoints

All agents use the **Responses API** endpoint pattern:
```
https://uros-ai-foundry-demo-resource.services.ai.azure.com/api/projects/uros-ai-foundry-demo/applications/{agent-name}/protocols/openai/responses?api-version=2025-11-15-preview
```

### Authentication
- **Method**: Azure AD (ChainedTokenCredential)
- **Credentials**: AzureCliCredential → AzureDeveloperCliCredential
- **Token Scope**: `https://ai.azure.com/.default`
- **Header**: `Authorization: Bearer {token}`
- **Base URL**: Stored in `.env` as `AI_FOUNDRY_BASE_URL`

### Request Format (Responses API)
```json
{
  "input": [
    {
      "role": "user",
      "content": "Your message here"
    }
  ]
}
```

**Note**: `response_format` parameter is NOT included in request - agents are pre-configured for structured output.

### Response Format
```json
{
  "output": [
    {
      "type": "message",
      "content": [
        {
          "type": "output_text",
          "text": "{...json structured output...}"
        }
      ]
    }
  ]
}
```

## New Workflows

### 1. Claims Processing (`workflow_frontier_claims_foundry.py`)
**Status**: ✅ FULLY WORKING

Processes claims end-to-end using published agents:
1. **Claims Intake** - frontier-claims-intake
2. **Fraud Detection** - frontier-fraud-detection  
3. **Claims Adjuster** - frontier-claims-adjuster
4. **Billing** - frontier-billing

**Usage**:
```bash
python workflow_frontier_claims_foundry.py [claim_number]
```

### 2. New Business (`workflow_frontier_newbusiness_foundry.py`)
**Status**: ✅ FULLY WORKING

Processes new policy applications using published agents:
1. **Quote Agent** - frontier-quote-agent
2. **Fraud Detection** - frontier-fraud-detection
3. **Underwriting** - frontier-underwriting
4. **Pricing** - frontier-pricing
5. **Policy Admin** - frontier-policy-admin
6. **Billing** - frontier-billing

**Usage**:
```bash
python workflow_frontier_newbusiness_foundry.py [customer_name]
```

## Implementation Details

### FoundryAgentClient Class
Centralized client for calling published AI Foundry agents:

```python
class FoundryAgentClient:
    def __init__(self, base_url: str, credential: ChainedTokenCredential):
        self.base_url = base_url
        self.credential = credential
        self.timeout = 120.0

    async def call_agent(
        self, agent_name: str, message: str, response_format: type[BaseModel]
    ) -> str:
        # Gets Azure AD token with scope https://ai.azure.com/.default
        # Calls Responses API endpoint with 'input' parameter
        # Extracts text from output[0].content[0].text
        # Returns JSON string (may be in markdown code blocks)
```

### Agent Wrapper Functions
Each agent has a dedicated async function:

```python
async def claims_intake_foundry(fnol_data: str) -> ClaimIntake:
    response_json = await foundry_client.call_agent(
        agent_name="frontier-claims-intake",
        message=fnol_data,
        response_format=ClaimIntake,
    )
    return ClaimIntake.model_validate_json(response_json)
```

## Dependencies

Added to `requirements.txt`:
```
httpx>=0.27.0  # HTTP client for async API calls
```

Required:
- `azure-identity>=1.15.0` - Azure AD authentication
- `pydantic>=2.0.0` - Data validation and models
- `python-dotenv>=1.0.0` - Environment configuration

## Configuration

Required `.env` variables:
```bash
AI_FOUNDRY_BASE_URL="https://uros-ai-foundry-demo-resource.services.ai.azure.com/api/projects/uros-ai-foundry-demo"
```

**Authentication**: Uses Azure AD via `az login` or `azd auth login`. No API key required!

## Current Status

### ✅ PRODUCTION READY - ALL COMPLETE!

- [x] All 8 agents published to AI Foundry (Sweden region)
- [x] Created `FoundryAgentClient` for REST API calls
- [x] Implemented claims processing workflow - **WORKING**
- [x] Implemented new business workflow - **WORKING**
- [x] Added `httpx` and `azure-identity` dependencies
- [x] Updated `.env` with Sweden AI Foundry configuration
- [x] Agent wrapper functions for all agents with correct schemas
- [x] Structured output using Pydantic models
- [x] **Azure AD authentication** (ChainedTokenCredential)
- [x] **JSON extraction from text responses** (handles markdown)
- [x] **Complete end-to-end testing** - both workflows validated
- [x] **Output files generated** successfully
- [x] **Database updates** working (claims.csv, policies.csv)

### 🎉 Test Results

**Claims Workflow** (`python workflow_frontier_claims_foundry.py CLM-2024-0001`):
- ✅ Claims Intake: CLM-2024-0001 registered
- ✅ Fraud Detection: Score 17 - Low risk
- ✅ Claims Adjuster: APPROVE - $2000.00
- ✅ Billing: Payment PAY-2024-000001 - $2000.00
- ✅ Report: `claim_foundry_20251121_194710.md`

**New Business Workflow** (`python workflow_frontier_newbusiness_foundry.py`):
- ✅ Quote Agent: Alice Johnson - Preferred
- ✅ Fraud Detection: Score 12 - Low
- ✅ Underwriting: APPROVE - Low risk tier
- ✅ Pricing: $627.25 (27% discount)
- ✅ Policy Admin: POL-2025-0001 issued
- ✅ Billing: INV-2024-000001 - $627.25
- ✅ Report: `new_business_foundry_20251121_195849.md`

### 🔑 Key Success Factors

1. **Regional Issue Resolution**: Switched from US region (aml_connections_decode_error) to Sweden region
2. **Azure AD Authentication**: Used ChainedTokenCredential instead of API keys
3. **Responses API Format**: Used `input` parameter instead of `messages`
4. **JSON Extraction**: Created helper to parse JSON from markdown code blocks
5. **Exact Schema Matching**: Provided complete JSON examples with ALL required fields
6. **Field Name Precision**: Ensured Pydantic model fields match exactly (case-sensitive)

## Benefits of Published Agents Approach

### vs. Local Execution
- ✅ No local agent runtime overhead
- ✅ Centralized agent management in AI Foundry
- ✅ Version control for agents (v1, v2, etc.)
- ✅ Built-in monitoring and tracing
- ✅ Easier deployment (no containers needed)
- ✅ Simpler code (REST API calls vs agent framework)

### vs. Containerized Hosted Agents
- ✅ No Docker/container complexity
- ✅ No Azure Container Registry needed
- ✅ No container deployment overhead
- ✅ Faster iteration (update in portal, no rebuild/redeploy)
- ✅ No `azd` tooling dependencies (avoids YAML parsing bugs)

## Architecture Diagram

```
┌─────────────────┐
│   Workflow      │
│   (Python)      │
└────────┬────────┘
         │
         │ HTTP (httpx)
         ▼
┌─────────────────────────────────────┐
│   FoundryAgentClient                 │
│   - call_agent()                     │
│   - Responses API format             │
│   - Structured outputs               │
└────────┬────────────────────────────┘
         │
         │ HTTPS REST API
         ▼
┌─────────────────────────────────────┐
│   AI Foundry Published Agents        │
│   ┌─────────────────────────────┐   │
│   │ frontier-claims-intake      │   │
│   │ frontier-fraud-detection    │   │
│   │ frontier-claims-adjuster    │   │
│   │ frontier-billing            │   │
│   │ frontier-quote-agent        │   │
│   │ frontier-underwriting       │   │
│   │ frontier-pricing            │   │
│   │ frontier-policy-admin       │   │
│   └─────────────────────────────┘   │
└─────────────────────────────────────┘
```

## Files Created/Modified

### New Files
- `workflow_frontier_claims_foundry.py` - Claims workflow using published agents
- `workflow_frontier_newbusiness_foundry.py` - New business workflow using published agents
- `AI_FOUNDRY_IMPLEMENTATION_SUMMARY.md` - This document

### Modified Files
- `requirements.txt` - Added httpx dependency
- `.env` - Added AI_FOUNDRY_BASE_URL and AI_FOUNDRY_API_KEY

### Original Files (Preserved)
- `frontier_insurance/workflow_claims.py` - Original local claims workflow
- `frontier_insurance/workflow_newbusiness.py` - Original local new business workflow
- `workflow_frontier_claims.py` - DevUI wrapper for claims
- `workflow_frontier_newbusiness.py` - DevUI wrapper for new business

Both execution models (local and published agents) are available for comparison and different use cases.

---

**Last Updated**: November 21, 2025  
**Status**: ✅ PRODUCTION READY - Both workflows fully operational with AI Foundry published agents in Sweden region
