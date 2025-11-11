# Frontier Insurance - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Option 1: Local Demo (No Azure Required)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up Azure OpenAI credentials
cp .env.example .env
# Edit .env with your Azure OpenAI API key and endpoint

# 3. Run the platform
devui . --port 8080

# 4. Open your browser
# Go to: http://localhost:8080
# Try: "Frontier Insurance - New Business" workflow
```

### Option 2: Full Azure Deployment

```bash
# 1. Login to Azure
az login

# 2. Deploy everything (10-15 minutes)
./infrastructure/deploy.sh dev westus2 frontier

# 3. Follow the on-screen instructions to:
#    - Configure secrets in Key Vault
#    - Deploy Azure Functions
#    - Test API endpoints
```

## 📚 Documentation Map

### 🎯 Start Here
- **[README.md](README.md)** - Project overview and quick start
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - What was delivered

### 🏗️ Architecture & Design
- **[ARCHITECTURE_OVERVIEW.md](ARCHITECTURE_OVERVIEW.md)** - Complete architecture
- **[infrastructure/database/DATA_MODEL.md](infrastructure/database/DATA_MODEL.md)** - Database design

### 🚀 Deployment
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Step-by-step deployment (12 steps)
- **[infrastructure/README.md](infrastructure/README.md)** - Infrastructure details

### 🤖 Copilot Integration
- **[infrastructure/api/COPILOT_INTEGRATION.md](infrastructure/api/COPILOT_INTEGRATION.md)** - M365 Copilot setup
- **[infrastructure/api/openapi-spec.yaml](infrastructure/api/openapi-spec.yaml)** - API specification

### 💼 Business Workflows
- **[frontier_insurance/README.md](frontier_insurance/README.md)** - Workflow details
- **[frontier_insurance/ARCHITECTURE.md](frontier_insurance/ARCHITECTURE.md)** - Agent specifications

## 🔑 Key Files

### Infrastructure (Bicep Templates)
```
infrastructure/bicep/
├── main.bicep                    # Main deployment template
└── modules/
    ├── cosmos-db.bicep          # Azure Cosmos DB
    ├── storage-account.bicep    # Blob Storage
    ├── function-app.bicep       # Azure Functions
    ├── service-bus.bicep        # Messaging
    └── ... (9 modules total)
```

### Database Schemas
```
infrastructure/database/
├── DATA_MODEL.md          # Complete ERD and documentation
├── sql_schema.sql         # Azure SQL schema
└── cosmosdb_schema.md     # Cosmos DB schema
```

### API & Functions
```
infrastructure/
├── api/
│   ├── openapi-spec.yaml           # OpenAPI 3.0 spec
│   └── COPILOT_INTEGRATION.md      # Copilot guide
└── functions/
    ├── new-business/function_app.py  # New business endpoint
    ├── claims/function_app.py        # Claims endpoint
    └── requirements.txt              # Dependencies
```

## 🎨 Usage Examples

### Local Workflow Testing (DevUI)

```bash
# Start DevUI
devui . --port 8080

# In browser:
1. Select "Frontier Insurance - New Business"
2. Input: "Alice Johnson" (or leave empty)
3. Watch the 6-agent workflow execute
4. See policy issued with premium calculation
```

### API Testing (Azure Functions)

```bash
# Test health endpoint
curl https://frontier-func-dev.azurewebsites.net/api/health

# Create new policy
curl -X POST https://frontier-func-dev.azurewebsites.net/api/new-business \
  -H "Content-Type: application/json" \
  -H "x-functions-key: <your-key>" \
  -d '{
    "customer_name": "Alice Johnson",
    "coverage_type": "Auto",
    "coverage_amount": 100000
  }'

# Process claim
curl -X POST https://frontier-func-dev.azurewebsites.net/api/claims \
  -H "Content-Type: application/json" \
  -H "x-functions-key: <your-key>" \
  -d '{
    "policy_number": "POL-2025-001234",
    "claim_description": "Minor accident",
    "incident_date": "2024-11-10"
  }'
```

### Copilot Usage (M365 Copilot)

```
User: "Create auto insurance for Alice Johnson with $100,000 coverage"

Copilot: I'll process that insurance application for you.
         [Calls /api/new-business endpoint]
         
         ✅ Policy POL-2025-001234 created successfully!
         - Coverage: Auto, $100,000
         - Annual Premium: $1,500
         - Monthly Premium: $135
         - Risk Tier: Low
         - Discounts: 25% (claim-free, good credit)
```

## 💰 Cost Overview

### Development (~$50-120/month)
- Cosmos DB: $25-50
- Azure Functions: $0-20
- Other services: $25-50

### Production (~$500-2,000/month)
- Fully scalable
- Auto-scaling databases
- Premium function plans
- API Management included

## 🔒 Security Checklist

- ✅ Secrets in Azure Key Vault (not in code)
- ✅ Azure AD OAuth 2.0 authentication
- ✅ TLS 1.2+ encryption
- ✅ RBAC for all resources
- ✅ Network isolation ready
- ✅ Complete audit trail

## 🐛 Troubleshooting

### Common Issues

**Issue**: `Module 'agent_framework' not found`
```bash
pip install -r requirements.txt
```

**Issue**: `Azure OpenAI authentication failed`
```bash
# Check your .env file
cat .env
# Verify API key and endpoint are correct
```

**Issue**: `Deployment fails with resource already exists`
```bash
# Delete existing resource group
az group delete --name frontier-insurance-dev-rg --yes
# Re-run deployment
./infrastructure/deploy.sh dev westus2 frontier
```

**Issue**: `Function app not responding`
```bash
# Check function app status
az functionapp show --name <function-app> --resource-group <rg> --query "state"

# Restart if needed
az functionapp restart --name <function-app> --resource-group <rg>
```

## 📞 Getting Help

### For Each Component:

| Component | Documentation |
|-----------|---------------|
| Infrastructure | [infrastructure/README.md](infrastructure/README.md) |
| API Endpoints | [infrastructure/api/COPILOT_INTEGRATION.md](infrastructure/api/COPILOT_INTEGRATION.md) |
| Workflows | [frontier_insurance/README.md](frontier_insurance/README.md) |
| Database | [infrastructure/database/DATA_MODEL.md](infrastructure/database/DATA_MODEL.md) |
| Deployment | [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) |

## ✅ Verification Checklist

After deployment, verify:

- [ ] DevUI works locally (http://localhost:8080)
- [ ] Azure resources deployed (check Azure Portal)
- [ ] API health endpoint responds
- [ ] Secrets configured in Key Vault
- [ ] Application Insights showing data
- [ ] Functions deployed and running
- [ ] Database containers created
- [ ] Storage containers exist

## 🎯 Next Steps

### For Development:
1. Test workflows locally with DevUI
2. Experiment with different scenarios
3. Review agent responses
4. Customize business rules

### For Production:
1. Complete Azure deployment
2. Set up Copilot Studio connector
3. Configure monitoring alerts
4. Run integration tests
5. Deploy to production

---

**Need more details?** See the comprehensive guides:
- [ARCHITECTURE_OVERVIEW.md](ARCHITECTURE_OVERVIEW.md)
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
