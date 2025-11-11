# Frontier Insurance - Advanced AI-Agent Native Architecture

## 🎯 Overview

Frontier Insurance is a **production-ready, AI-Agent Native insurance platform** built on the Microsoft Azure stack. This platform demonstrates how AI agents can orchestrate complex insurance workflows from quote generation to claims settlement, with full integration into Microsoft 365 Copilot and Copilot Studio.

### Key Features

✅ **Advanced Data Architecture**
- Comprehensive entity-relationship model with 11 core entities
- Dual database support (Azure Cosmos DB + Azure SQL)
- Event sourcing for complete audit trail
- Scalable to millions of policies and claims

✅ **Azure-Native Infrastructure**
- Complete Bicep templates for one-command deployment
- Azure Functions for serverless workflow orchestration
- Service Bus for reliable messaging
- Event Grid for event-driven architecture
- Application Insights for monitoring

✅ **Copilot Integration**
- REST API endpoints for all workflows
- OpenAPI 3.0 specification
- Copilot Studio connector configuration
- M365 Copilot plugin support
- Natural language workflow triggering

✅ **AI-Agent Workflows**
- 11 specialized AI agents
- New business processing (Quote → Policy)
- Claims processing (FNOL → Settlement)
- Advanced fraud detection
- Dynamic pricing with discounts

✅ **DevUI & Monitoring**
- Visual workflow debugging
- Real-time execution monitoring
- Performance analytics dashboard
- Cost tracking and optimization

## 📁 Project Structure

```
insurance-ai-platform/
├── frontier_insurance/          # Core insurance workflows
│   ├── models.py               # Pydantic data models
│   ├── workflow_newbusiness.py # New business workflow
│   ├── workflow_claims.py      # Claims workflow
│   ├── data/                   # CSV databases (legacy)
│   │   ├── customers.csv
│   │   ├── policies.csv
│   │   └── claims.csv
│   └── output/                 # Workflow results
│
├── infrastructure/              # Azure infrastructure as code
│   ├── bicep/                  # Bicep templates
│   │   ├── main.bicep         # Main deployment
│   │   └── modules/           # Reusable modules
│   │       ├── cosmos-db.bicep
│   │       ├── sql-database.bicep
│   │       ├── storage-account.bicep
│   │       ├── service-bus.bicep
│   │       ├── function-app.bicep
│   │       └── ...
│   │
│   ├── database/               # Database schemas
│   │   ├── DATA_MODEL.md      # ERD & documentation
│   │   ├── sql_schema.sql     # Azure SQL schema
│   │   └── cosmosdb_schema.md # Cosmos DB schema
│   │
│   ├── functions/              # Azure Functions
│   │   ├── new-business/      # New business API
│   │   ├── claims/            # Claims API
│   │   └── shared/            # Shared utilities
│   │
│   ├── api/                    # API documentation
│   │   ├── openapi-spec.yaml  # OpenAPI 3.0 spec
│   │   └── COPILOT_INTEGRATION.md
│   │
│   ├── deploy.sh              # Deployment script
│   └── README.md              # Infrastructure docs
│
├── underwriting/               # Underwriting workflow
├── claims_single/              # Single claim processing
├── claims_batch/               # Batch claims processing
├── docs/                       # Documentation
├── .env.example               # Environment template
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🚀 Quick Start

### Option 1: Local Development (Existing CSV-based)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure Azure OpenAI
cp .env.example .env
# Edit .env with your Azure OpenAI credentials

# 3. Run DevUI
devui . --port 8080

# 4. Open browser
# http://localhost:8080
```

### Option 2: Full Azure Deployment

```bash
# 1. Login to Azure
az login
az account set --subscription "<your-subscription-id>"

# 2. Deploy infrastructure (one command!)
./infrastructure/deploy.sh dev westus2 frontier

# 3. Configure secrets in Key Vault
# Follow instructions from deployment output

# 4. Deploy Azure Functions
cd infrastructure/functions
func azure functionapp publish <function-app-name>

# 5. Test API endpoints
curl https://<function-app>.azurewebsites.net/api/health
```

## 📊 Architecture Overview

### High-Level Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                   Microsoft 365 Copilot                       │
│              "Process insurance for Alice Johnson"           │
└────────────────────────┬─────────────────────────────────────┘
                         │ HTTPS
                         ▼
┌──────────────────────────────────────────────────────────────┐
│              Azure API Management (Gateway)                   │
│  • Authentication • Rate Limiting • API Versioning           │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                   Azure Functions                             │
│  ┌────────────────┐  ┌─────────────┐  ┌─────────────────┐   │
│  │  New Business  │  │   Claims    │  │  Policy Mgmt    │   │
│  │  Endpoint      │  │   Endpoint  │  │  Endpoint       │   │
│  └────────────────┘  └─────────────┘  └─────────────────┘   │
└────────┬────────────────────┬───────────────┬────────────────┘
         │                    │               │
         ▼                    ▼               ▼
┌──────────────────────────────────────────────────────────────┐
│              AI Agent Workflow Orchestrator                   │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐    │
│  │ Quote Agent │→│ Fraud Agent  │→│ Underwriting    │    │
│  └─────────────┘  └──────────────┘  │ Agent           │    │
│                                      └─────┬────────────┘    │
│  ┌─────────────┐  ┌──────────────┐       │                  │
│  │Policy Agent │←│ Pricing Agent│←───────┘                  │
│  └─────────────┘  └──────────────┘                           │
└────────┬────────────────────┬──────────────────────────────┘
         │                    │
         ▼                    ▼
┌─────────────────┐  ┌──────────────────┐
│   Cosmos DB     │  │  Event Grid      │
│  • Customers    │  │  • Policy Events │
│  • Policies     │  │  • Claim Events  │
│  • Claims       │  └──────────────────┘
│  • Events       │
│  • Workflows    │  ┌──────────────────┐
└─────────────────┘  │  Service Bus     │
                     │  • Queues        │
┌─────────────────┐  │  • Topics        │
│  Blob Storage   │  └──────────────────┘
│  • Documents    │
│  • Photos       │  ┌──────────────────┐
└─────────────────┘  │ App Insights     │
                     │ • Monitoring     │
                     │ • Analytics      │
                     └──────────────────┘
```

### Data Model (Simplified)

```
┌─────────────┐
│  CUSTOMER   │
│ customer_id │───┐
│ name        │   │
│ credit_score│   │ 1:N
└─────────────┘   │
                  ▼
              ┌─────────────┐
              │   POLICY    │
              │ policy_id   │───┐
              │ customer_id │   │
              │ premium     │   │ 1:N
              │ status      │   │
              └─────────────┘   ▼
                            ┌─────────────┐
                            │   CLAIM     │
                            │ claim_id    │
                            │ policy_id   │
                            │ amount      │
                            │ status      │
                            └─────────────┘

              ┌──────────────────┐
              │ WORKFLOW_EXEC    │
              │ execution_id     │
              │ workflow_name    │
              │ status           │
              │ duration_ms      │
              └──────────────────┘
                       │ 1:N
                       ▼
              ┌──────────────────┐
              │ WORKFLOW_STEP    │
              │ step_id          │
              │ agent_id         │
              │ decision         │
              │ confidence       │
              └──────────────────┘
```

## 🔧 Configuration

### Environment Variables

**Azure OpenAI** (Required):
```bash
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-10-21
```

**Azure Infrastructure** (After deployment):
```bash
COSMOS_DB_ENDPOINT=https://frontier-cosmos-xyz.documents.azure.com:443/
AZURE_STORAGE_ACCOUNT=frontierstoragexyz
AZURE_KEY_VAULT_URI=https://frontier-kv-xyz.vault.azure.net/
AZURE_FUNCTION_APP=frontier-func-dev
APPLICATIONINSIGHTS_CONNECTION_STRING=InstrumentationKey=...
```

## 📖 Documentation

- **[Infrastructure README](infrastructure/README.md)** - Azure deployment guide
- **[Data Model](infrastructure/database/DATA_MODEL.md)** - Complete ERD and schema
- **[Copilot Integration](infrastructure/api/COPILOT_INTEGRATION.md)** - M365 Copilot setup
- **[OpenAPI Spec](infrastructure/api/openapi-spec.yaml)** - API documentation
- **[Frontier Insurance README](frontier_insurance/README.md)** - Workflow details
- **[Installation Guide](docs/INSTALLATION.md)** - Detailed setup
- **[Usage Guide](docs/USAGE.md)** - How to use workflows
- **[Architecture](docs/ARCHITECTURE.md)** - System architecture

## 🎨 Copilot Integration Examples

### Natural Language Workflow Triggers

**New Business Application**:
```
User: "Create auto insurance for Alice Johnson with $100,000 coverage"

Copilot: [Calls POST /api/new-business]
         ✅ Policy POL-2025-001234 issued successfully!
         - Annual Premium: $1,500
         - Risk Tier: Low
         - 25% discount applied
```

**Claims Processing**:
```
User: "File a claim for policy POL-2025-001234: minor car accident"

Copilot: [Calls POST /api/claims]
         ✅ Claim CLM-2025-001235 approved!
         - Settlement: $2,500
         - Payment in 3-5 days
```

**Policy Lookup**:
```
User: "Show me policy POL-2025-001234"

Copilot: [Calls GET /api/policies/POL-2025-001234]
         📋 Policy Details:
         - Customer: Alice Johnson
         - Coverage: Auto, $100,000
         - Status: Active
         - Next payment: Feb 1, 2025
```

## 💰 Cost Estimation

### Development Environment (~$50-120/month)
- Cosmos DB: $25-50 (serverless/400 RU/s)
- Azure Functions: $0-20 (consumption plan)
- Service Bus: $10 (Basic tier)
- Storage: $1-5
- Application Insights: $5-10
- **Total: ~$50-120/month**

### Production Environment (~$500-2000/month)
- Cosmos DB: $200-800 (autoscale)
- Azure Functions: $50-200 (Premium plan)
- Service Bus: $50-100 (Standard)
- Azure SQL: $100-500 (Standard tier)
- Storage: $20-100
- API Management: $100-500
- Application Insights: $50-200
- **Total: ~$500-2000/month**

## 🔒 Security Features

- ✅ Azure AD OAuth 2.0 authentication
- ✅ Secrets stored in Azure Key Vault
- ✅ TLS 1.2+ encryption in transit
- ✅ Encryption at rest for all data
- ✅ RBAC for resource access
- ✅ Network isolation with VNet
- ✅ Complete audit trail via events
- ✅ Advanced Threat Protection

## 📊 Monitoring & Observability

### Application Insights Dashboards

**Workflow Performance**:
```kusto
customEvents
| where name == "WorkflowExecution"
| summarize avg(duration_ms), count() by workflow_name
```

**Agent Performance**:
```kusto
customMetrics
| where name == "AgentExecutionTime"
| summarize avg(value) by agent_name
```

**Error Tracking**:
```kusto
exceptions
| summarize count() by type, bin(timestamp, 1h)
```

## 🧪 Testing

### Test API Endpoints

```bash
# Health check
curl https://<function-app>.azurewebsites.net/api/health

# New business
curl -X POST https://<function-app>.azurewebsites.net/api/new-business \
  -H "Content-Type: application/json" \
  -d '{"customer_name": "Alice Johnson", "coverage_type": "Auto"}'

# Claims
curl -X POST https://<function-app>.azurewebsites.net/api/claims \
  -H "Content-Type: application/json" \
  -d '{"policy_number": "POL-2025-001234", "claim_description": "Minor accident"}'
```

### Test with DevUI

```bash
# Start DevUI
devui . --port 8080

# Open browser and test workflows visually
```

## 🚀 Deployment Checklist

- [ ] Azure subscription with Contributor access
- [ ] Azure CLI installed and logged in
- [ ] Azure OpenAI service deployed
- [ ] Run `./infrastructure/deploy.sh`
- [ ] Configure secrets in Key Vault
- [ ] Deploy Azure Functions
- [ ] Test API endpoints
- [ ] Set up Copilot Studio connector
- [ ] Test M365 Copilot integration
- [ ] Configure monitoring alerts
- [ ] Review security settings
- [ ] Run integration tests

## 🤝 Contributing

This is a demonstration project showcasing:
- AI-Agent Native architecture patterns
- Azure infrastructure best practices
- Copilot integration techniques
- Production-ready insurance workflows

To extend:
1. Add new agents to workflows
2. Create new workflow types
3. Enhance data model
4. Add new API endpoints
5. Build custom Copilot plugins

## 📧 Support

**Infrastructure Issues**: See [infrastructure/README.md](infrastructure/README.md)
**Workflow Issues**: See [frontier_insurance/README.md](frontier_insurance/README.md)
**API Issues**: See [infrastructure/api/COPILOT_INTEGRATION.md](infrastructure/api/COPILOT_INTEGRATION.md)

## 📝 License

This project demonstrates the use of Microsoft Agent Framework and Azure services for insurance workflows.

---

**🏆 Built with Microsoft Azure Stack | Production-Ready | Copilot-Enabled**

*Frontier Insurance: Where AI meets insurance innovation*
