# Changelog

All notable changes to the Insurance AI Platform project will be documented in this file.

## [Unreleased] - 2024-11-25

### Added - Customer Portal Production Deployment 🚀

#### Customer Portal Features
- **Customer Registration**: Self-service registration with email validation and duplicate detection
- **Customer Dashboard**: Displays policies and claims filtered by customer email
- **Pre-populated Forms**: Insurance applications and claims auto-fill customer data from localStorage
- **SPA Routing**: Proper client-side routing with 404 fallback handling

#### Backend API Endpoints
- `POST /api/customers/register` - Register new customers with validation
- `GET /api/customers/{id}` - Retrieve customer by ID (email)
- `GET /api/customers/email/{email}` - Check if customer exists
- `GET /api/customer/policies?customer_id={email}` - Get customer policies (strict filtering)
- `GET /api/customer/claims?customer_id={email}` - Get customer claims (strict filtering)

### Fixed - Critical Production Bugs 🐛

#### Backend Fixes
- ✅ **Policy Visibility**: Fixed customer_id filtering in get_customer_policies endpoint
- ✅ **Claims Type Errors**: Added type-safe decision handling (supports string/dict)
- ✅ **Settlement Parsing**: Robust settlement_amount parsing (handles "$2,000" and text like "Pending investigation")
- ✅ **Customer Filtering**: Strict email matching (was showing other customers' data)
- ✅ **Quote Data**: Store complete quote data (all fields) instead of subset
- ✅ **Workflow IDs**: Remove truncation from claim_number (was causing 404 errors)

#### Frontend Fixes
- ✅ **404 on Refresh**: Added staticwebapp.config.json for SPA routing
- ✅ **Double Dollar Signs**: Fixed settlement display ($$2000 → $2000)
- ✅ **Navigation**: All Cancel/Back buttons navigate to /dashboard
- ✅ **Quote Display**: Show all quote fields (coverage_amount, expiration_date, details)

#### Infrastructure Fixes
- ✅ **Cosmos DB Access**: Permanent publicNetworkAccess enabled with IP whitelist
- ✅ **Container Deployment**: Use timestamped image tags (not :latest) to force updates
- ✅ **CORS**: Configured for Static Web App access

### Changed

#### Backend (src/api/app.py)
- Line 347: Store complete quote via `quote_data.model_dump()`
- Lines 1272-1290: Type-safe claims decision and settlement parsing
- Line 1290: Remove workflow_id truncation
- Line 906: Use email as customer_id in quotes
- Lines 1019-1310: Customer management endpoints

#### Frontend
- **AgentOutput.tsx** Line 137: Remove duplicate $ formatting
- **InsuranceApplication.tsx** Lines 38-54: Load customer from localStorage
- **QuoteResultPage.tsx**: Navigate to /dashboard instead of /
- **api.types.ts**: Added Customer and CustomerRegistration interfaces
- **staticwebapp.config.json**: SPA routing fallback

### Deployment History

- **Revision 0000012** (11:16 UTC): Initial policy filtering + SPA routing
- **Revision 0000013** (11:41 UTC): Claims error handling + strict filtering  
- **Revision 0000014** (12:05 UTC): Complete quote data + full workflow IDs ← **CURRENT PRODUCTION**

### Documentation
- **TEST_LOCAL.md**: Local testing guide (backend, frontend with real/mock APIs)
- **DEPLOYMENT_GUIDE.md**: Comprehensive deployment documentation
- Updated **.gitignore**: Exclude .env.production, .deployment-info.json, .deploy-cache.json

### Infrastructure
- Fixed Bicep syntax errors in main.bicep and static-web-app.bicep
- Removed unused Bicep parameters
- Fixed deployment token security warning

---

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
