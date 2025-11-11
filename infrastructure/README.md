# Frontier Insurance - Azure Infrastructure

## Overview
This directory contains all Azure infrastructure-as-code (IaC) for deploying the Frontier Insurance AI-Agent Native platform on Microsoft Azure.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    M365 Copilot / Copilot Studio            │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTPS
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              Azure API Management (Optional)                 │
│                 • API Gateway                                │
│                 • Authentication                             │
│                 • Rate limiting                              │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                   Azure Functions                            │
│  • Workflow Orchestration (HTTP Triggers)                   │
│  • New Business Processing                                  │
│  • Claims Processing                                        │
│  • Policy Management                                        │
└────────┬──────────────────────────┬────────────┬────────────┘
         │                          │            │
         ▼                          ▼            ▼
┌──────────────────┐    ┌──────────────────┐   ┌──────────────┐
│   Cosmos DB      │    │   Event Grid     │   │ Service Bus  │
│  • Customers     │    │  • Policy Events │   │  • Queues    │
│  • Policies      │    │  • Claim Events  │   │  • Topics    │
│  • Claims        │    │  • Workflow      │   │              │
│  • Events        │    │    Events        │   │              │
└──────────────────┘    └──────────────────┘   └──────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────┐
│              Azure Blob Storage                               │
│  • Policy Documents                                          │
│  • Claims Photos                                             │
│  • Applications                                              │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│              Observability & Security                         │
│  • Application Insights (monitoring)                         │
│  • Log Analytics (logging)                                   │
│  • Key Vault (secrets)                                       │
└──────────────────────────────────────────────────────────────┘
```

## Components

### Core Azure Services

1. **Azure Cosmos DB** (NoSQL Database)
   - Globally distributed, multi-model database
   - Containers: customers, policies, claims, events, workflows
   - Auto-scaling with RU/s optimization
   - Event sourcing support

2. **Azure SQL Database** (Optional - Relational Database)
   - ACID compliant transactions
   - Complex queries and reporting
   - Can run alongside Cosmos DB for hybrid approach

3. **Azure Blob Storage**
   - Document storage (policies, applications, claims photos)
   - Tiered storage for cost optimization
   - Lifecycle management

4. **Azure Functions** (Serverless Compute)
   - HTTP-triggered workflow endpoints
   - Event-driven processing
   - Auto-scaling based on load
   - Python 3.11 runtime

5. **Azure Service Bus** (Messaging)
   - Reliable message queuing
   - Topics and subscriptions for pub/sub
   - Dead-letter queues for error handling

6. **Azure Event Grid** (Event Routing)
   - Event-driven architecture
   - CloudEvents schema
   - Real-time event delivery

7. **Azure Key Vault** (Secrets Management)
   - Secure storage for API keys
   - Database connection strings
   - Certificates and encryption keys

8. **Application Insights** (Monitoring)
   - Performance monitoring
   - Custom metrics and events
   - Distributed tracing
   - Live metrics stream

9. **Azure API Management** (Optional - API Gateway)
   - API versioning and documentation
   - OAuth/Azure AD authentication
   - Rate limiting and throttling
   - Developer portal

## Directory Structure

```
infrastructure/
├── bicep/                      # Infrastructure as Code
│   ├── main.bicep             # Main deployment template
│   └── modules/               # Reusable modules
│       ├── cosmos-db.bicep
│       ├── sql-database.bicep
│       ├── storage-account.bicep
│       ├── key-vault.bicep
│       ├── service-bus.bicep
│       ├── event-grid.bicep
│       ├── function-app.bicep
│       ├── log-analytics.bicep
│       └── app-insights.bicep
│
├── database/                   # Database schemas
│   ├── DATA_MODEL.md          # ERD and data model documentation
│   ├── sql_schema.sql         # Azure SQL schema
│   └── cosmosdb_schema.md     # Cosmos DB schema
│
├── functions/                  # Azure Functions code
│   ├── new-business/          # New business workflow endpoint
│   ├── claims/                # Claims processing endpoint
│   └── shared/                # Shared utilities
│
├── scripts/                    # Deployment and utility scripts
│   ├── initialize_database.py
│   ├── migrate_csv_to_db.py
│   └── test_endpoints.py
│
├── deploy.sh                   # Main deployment script
└── README.md                   # This file
```

## Prerequisites

1. **Azure Subscription**
   - Active Azure subscription
   - Contributor or Owner role

2. **Azure CLI**
   ```bash
   # Install Azure CLI
   curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
   
   # Login
   az login
   
   # Set subscription
   az account set --subscription "<subscription-id>"
   ```

3. **Azure OpenAI Service**
   - Deployed Azure OpenAI service with GPT-4 model
   - API key and endpoint

## Deployment

### Quick Start (One-Command Deployment)

```bash
# Deploy to dev environment
./infrastructure/deploy.sh dev westus2 frontier

# Deploy to production
./infrastructure/deploy.sh prod westus2 frontier <subscription-id>
```

### Manual Deployment Steps

1. **Deploy Infrastructure**
   ```bash
   az deployment sub create \
     --location westus2 \
     --template-file infrastructure/bicep/main.bicep \
     --parameters environment=dev resourcePrefix=frontier
   ```

2. **Get Deployment Outputs**
   ```bash
   az deployment sub show \
     --name <deployment-name> \
     --query properties.outputs
   ```

3. **Configure Secrets**
   ```bash
   # Get Key Vault name from outputs
   KEY_VAULT_NAME=<your-key-vault-name>
   
   # Set Azure OpenAI credentials
   az keyvault secret set \
     --vault-name $KEY_VAULT_NAME \
     --name "AzureOpenAIKey" \
     --value "<your-api-key>"
   
   az keyvault secret set \
     --vault-name $KEY_VAULT_NAME \
     --name "AzureOpenAIEndpoint" \
     --value "<your-endpoint>"
   
   # Set Cosmos DB connection string
   COSMOS_KEY=$(az cosmosdb keys list --name <cosmos-account> --resource-group <rg> --query primaryMasterKey -o tsv)
   az keyvault secret set \
     --vault-name $KEY_VAULT_NAME \
     --name "CosmosDBKey" \
     --value "$COSMOS_KEY"
   ```

4. **Initialize Database**
   ```bash
   python infrastructure/scripts/initialize_database.py
   ```

5. **Deploy Functions**
   ```bash
   cd infrastructure/functions
   func azure functionapp publish <function-app-name>
   ```

## Configuration

### Environment Variables

Create `.env.azure` file with deployment outputs:

```bash
# Azure Infrastructure
AZURE_RESOURCE_GROUP=frontier-insurance-dev-rg
AZURE_SUBSCRIPTION_ID=<your-subscription-id>

# Cosmos DB
COSMOS_DB_ENDPOINT=https://frontier-cosmos-xyz.documents.azure.com:443/
COSMOS_DB_DATABASE=frontier-insurance

# Storage
AZURE_STORAGE_ACCOUNT=frontierstoragexyz
AZURE_STORAGE_CONNECTION_STRING=<from-key-vault>

# Key Vault
AZURE_KEY_VAULT_URI=https://frontier-kv-xyz.vault.azure.net/

# Azure Functions
AZURE_FUNCTION_APP=frontier-func-dev
AZURE_FUNCTION_APP_URL=https://frontier-func-dev.azurewebsites.net

# Application Insights
APPLICATIONINSIGHTS_CONNECTION_STRING=InstrumentationKey=...

# Azure OpenAI
AZURE_OPENAI_ENDPOINT=<your-endpoint>
AZURE_OPENAI_API_KEY=<from-key-vault>
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-10-21
```

## Cost Estimation

### Development Environment (~$50-120/month)
- **Cosmos DB**: $25-50/month (serverless or 400 RU/s)
- **Azure SQL**: $5-15/month (Basic tier) - Optional
- **Storage Account**: $1-5/month
- **Azure Functions**: $0-20/month (consumption plan)
- **Service Bus**: $10/month (Basic tier)
- **Event Grid**: $1/month (pay-per-event)
- **Key Vault**: $1/month
- **Application Insights**: $5-10/month

### Production Environment (~$500-2000/month)
- **Cosmos DB**: $200-800/month (autoscale 4000-40000 RU/s)
- **Azure SQL**: $100-500/month (Standard/Premium)
- **Storage Account**: $20-100/month
- **Azure Functions**: $50-200/month (Premium plan with VNet)
- **Service Bus**: $50-100/month (Standard/Premium)
- **Event Grid**: $10-50/month
- **Key Vault**: $5/month
- **Application Insights**: $50-200/month
- **API Management**: $100-500/month (Developer/Standard tier)

## Monitoring & Operations

### Application Insights Queries

**Workflow Performance**
```kusto
customEvents
| where name == "WorkflowExecution"
| summarize avg(duration_ms), count() by workflow_name
| order by count_ desc
```

**Error Rate**
```kusto
traces
| where severityLevel >= 3
| summarize count() by bin(timestamp, 1h)
```

**Agent Performance**
```kusto
customMetrics
| where name == "AgentExecutionTime"
| summarize avg(value), max(value) by agent_name
```

### Accessing Logs

```bash
# Stream function logs
az webapp log tail --name <function-app-name> --resource-group <rg>

# Query Application Insights
az monitor app-insights query \
  --app <app-insights-name> \
  --analytics-query "traces | take 10"
```

## API Endpoints

After deployment, these endpoints are available:

### New Business Workflow
```
POST https://<function-app>.azurewebsites.net/api/new-business
Content-Type: application/json

{
  "customer_name": "Alice Johnson",
  "coverage_type": "Auto"
}
```

### Claims Processing
```
POST https://<function-app>.azurewebsites.net/api/claims
Content-Type: application/json

{
  "policy_number": "POL-2025-001234",
  "claim_description": "Minor accident"
}
```

### Health Check
```
GET https://<function-app>.azurewebsites.net/api/health
```

## Copilot Integration

See [COPILOT_INTEGRATION.md](./COPILOT_INTEGRATION.md) for:
- M365 Copilot setup
- Copilot Studio connector configuration
- API schema definitions
- Example prompts

## Security

### Best Practices Implemented

1. **Secrets Management**: All secrets in Key Vault
2. **Network Security**: VNet integration for Functions (Production)
3. **Authentication**: Azure AD OAuth for API endpoints
4. **Encryption**: TLS 1.2+ for all traffic, encryption at rest
5. **RBAC**: Role-based access control for all resources
6. **Firewall**: IP restrictions on Storage and Cosmos DB
7. **Audit Logging**: All operations logged to Application Insights

### Security Checklist

- [ ] Enable Managed Identity for Functions
- [ ] Configure VNet integration
- [ ] Set up Private Endpoints for Cosmos DB
- [ ] Enable Azure AD authentication for APIs
- [ ] Configure IP restrictions
- [ ] Enable Advanced Threat Protection
- [ ] Set up Azure Sentinel for SIEM

## Troubleshooting

### Common Issues

**Issue**: Deployment fails with "Resource already exists"
```bash
# Solution: Delete existing resources or use different names
az group delete --name <resource-group> --yes
```

**Issue**: Functions can't connect to Cosmos DB
```bash
# Solution: Check firewall rules
az cosmosdb update --name <cosmos-account> --resource-group <rg> \
  --enable-public-network true
```

**Issue**: High Cosmos DB costs
```bash
# Solution: Switch to serverless or reduce RU/s
az cosmosdb sql database throughput update \
  --account-name <cosmos-account> \
  --resource-group <rg> \
  --name frontier-insurance \
  --throughput 400
```

## Cleanup

To delete all resources:

```bash
# Delete resource group (removes all resources)
az group delete --name <resource-group-name> --yes --no-wait
```

## Next Steps

1. ✅ Deploy infrastructure
2. ✅ Configure secrets
3. ✅ Initialize database
4. ⏭️ Deploy Azure Functions
5. ⏭️ Set up Copilot integration
6. ⏭️ Configure monitoring alerts
7. ⏭️ Run integration tests

## Support

For issues with:
- **Azure Infrastructure**: Review Azure documentation
- **Bicep Templates**: Check [Bicep docs](https://docs.microsoft.com/azure/azure-resource-manager/bicep/)
- **Frontier Insurance**: See main [README.md](../README.md)

---

**Built with ❤️ for Microsoft Azure Stack**
