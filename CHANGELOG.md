# Changelog

All notable changes to the Insurance AI Platform project will be documented in this file.

## [1.1.0] - 2025-11-21

### Added - AI Foundry Published Agents Integration ✨

#### New Workflows
- **`workflow_frontier_claims_foundry.py`** - Claims processing using AI Foundry published agents
- **`workflow_frontier_newbusiness_foundry.py`** - New business workflow using AI Foundry published agents

#### Features
- ✅ **Azure AD Authentication** - Uses ChainedTokenCredential (no API keys required)
- ✅ **REST API Integration** - Direct calls to published agents via Responses API
- ✅ **JSON Extraction Helper** - Handles markdown code blocks and plain JSON
- ✅ **Complete Schema Validation** - All Pydantic models validated end-to-end
- ✅ **Sweden Region Deployment** - Resolved regional `aml_connections_decode_error`
- ✅ **Production Ready** - Both workflows fully tested and operational

#### Infrastructure
- Published 8 agents to Azure AI Foundry (Sweden region):
  - `frontier-claims-intake`
  - `frontier-fraud-detection`
  - `frontier-claims-adjuster`
  - `frontier-billing`
  - `frontier-quote-agent`
  - `frontier-underwriting`
  - `frontier-pricing`
  - `frontier-policy-admin`

#### Dependencies
- Added `httpx>=0.27.0` for async HTTP client
- Updated `.env.example` with AI Foundry configuration template

#### Documentation
- **`AI_FOUNDRY_IMPLEMENTATION_SUMMARY.md`** - Complete implementation guide
- Updated **`README.md`** with AI Foundry workflows section
- Added success metrics and test results

### Technical Details

#### Authentication Pattern
```python
from azure.identity import ChainedTokenCredential, AzureCliCredential, AzureDeveloperCliCredential

credential = ChainedTokenCredential(
    AzureCliCredential(),
    AzureDeveloperCliCredential()
)
# Token scope: https://ai.azure.com/.default
```

#### API Format
- **Request**: `{"input": [{"role": "user", "content": "..."}]}`
- **Response**: `{"output": [{"content": [{"text": "..."}]}]}`
- **Endpoint**: `.../applications/{agent-name}/protocols/openai/responses`

#### Test Results

**Claims Workflow** (CLM-2024-0001):
- Claims Intake: ✅ Registered
- Fraud Detection: ✅ Score 17 (Low risk)
- Claims Adjuster: ✅ APPROVE - $2000.00
- Billing: ✅ Payment processed
- Output: `claim_foundry_20251121_194710.md`

**New Business Workflow** (Alice Johnson):
- Quote Agent: ✅ Preferred classification
- Fraud Detection: ✅ Score 12 (Low risk)
- Underwriting: ✅ APPROVE - Low tier
- Pricing: ✅ $627.25 (27% discount)
- Policy Admin: ✅ POL-2025-0001 issued
- Billing: ✅ Invoice generated
- Output: `new_business_foundry_20251121_195849.md`

### Benefits

#### vs. Local Execution
- No local agent runtime overhead
- Centralized agent management
- Version control (v1, v2, etc.)
- Built-in monitoring/tracing
- Simpler code (REST vs framework)

#### vs. Containerized Deployment
- No Docker complexity
- No container registry needed
- Faster iteration (update in portal)
- No `azd` tooling dependencies

### Breaking Changes
None - original local execution workflows remain unchanged

### Migration Notes
- Both execution models available (local and published agents)
- Published agent workflows have `_foundry` suffix
- Requires Azure CLI login: `az login` or `azd auth login`

---

## [1.0.0] - 2024-11-10

### Initial Release
- Frontier Insurance complete platform
- Multi-agent workflows (underwriting, claims, batch)
- DevUI integration
- Sample data and documentation
