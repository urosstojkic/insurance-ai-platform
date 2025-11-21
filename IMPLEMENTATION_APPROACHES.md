# Frontier Insurance - Implementation Approaches

This document provides a quick reference for the three different ways Frontier Insurance is implemented in this project.

## Overview

| Approach | Files | Database | Deployment | Best For |
|----------|-------|----------|------------|----------|
| 🚀 **AI Foundry** | `workflow_*_foundry.py` | CSV (dev) | Azure AI Foundry | Production + Simplicity |
| 🏠 **Local** | `frontier_insurance/workflow_*.py` | CSV | Local machine | Development + Demos |
| ☁️ **Azure** | `infrastructure/` + `hosted_agents/` | Cosmos DB | Container Apps + APIs | Enterprise |

---

## 🚀 AI Foundry Published Agents

**Location**: Root directory  
**Files**: 
- `workflow_frontier_claims_foundry.py`
- `workflow_frontier_newbusiness_foundry.py`

**How It Works**:
1. Agents published in Azure AI Foundry portal
2. Workflows call agents via REST API
3. Azure AD authentication (no API keys)
4. Responses parsed from JSON text

**Execution**:
```bash
# Requires: az login
python workflow_frontier_claims_foundry.py [claim_number]
python workflow_frontier_newbusiness_foundry.py [customer_name]
```

**Pros**:
- ✅ Simplest production deployment
- ✅ Centralized agent management
- ✅ Version control (v1, v2, etc.)
- ✅ Built-in monitoring
- ✅ No container complexity

**Cons**:
- ⚠️ Requires Azure AI Foundry project
- ⚠️ Needs Azure AD authentication
- ⚠️ Development CSV database (not Cosmos DB yet)

**Use Cases**:
- Quick production deployment
- Managed agent lifecycle
- Teams wanting Azure-hosted agents without full infrastructure

---

## 🏠 Local Agent Execution

**Location**: `frontier_insurance/` directory  
**Files**:
- `workflow_claims.py`
- `workflow_newbusiness.py`
- `models.py`
- `data/*.csv`

**How It Works**:
1. Agents created and run locally using Agent Framework
2. Data stored in CSV files
3. DevUI available for visual debugging
4. Azure OpenAI for LLM calls only

**Execution**:
```bash
cd frontier_insurance
python workflow_claims.py
python workflow_newbusiness.py

# Or with DevUI:
devui . --port 8097
```

**Pros**:
- ✅ Simplest setup (no Azure infrastructure)
- ✅ Complete control over agent code
- ✅ Fast iteration
- ✅ DevUI debugging
- ✅ No cloud costs (except Azure OpenAI)

**Cons**:
- ⚠️ Single machine performance
- ⚠️ CSV not suitable for production
- ⚠️ No distributed execution

**Use Cases**:
- Learning multi-agent patterns
- Local development and testing
- Demos without Azure infrastructure
- Debugging agent interactions

---

## ☁️ Azure Full Deployment

**Location**: `infrastructure/` + `ai_foundry/` + `hosted_agents/`  
**Files**:
- `infrastructure/bicep/` - Infrastructure as Code
- `infrastructure/api/` - REST API specs
- `infrastructure/database/` - Cosmos DB schemas
- `hosted_agents/` - Container-ready agents
- `ai_foundry/deployment/` - Deployment scripts

**How It Works**:
1. Bicep templates deploy Azure resources
2. Agents run in Container Apps or AI Foundry
3. REST APIs expose workflows
4. Cosmos DB stores data
5. Application Insights monitors

**Execution**:
```bash
cd infrastructure
# Follow DEPLOYMENT_GUIDE.md
./deploy.sh
```

**Pros**:
- ✅ Production-grade infrastructure
- ✅ Cosmos DB with RBAC
- ✅ Auto-scaling
- ✅ Full monitoring
- ✅ Public API endpoints
- ✅ Enterprise security

**Cons**:
- ⚠️ Complex setup
- ⚠️ Higher Azure costs
- ⚠️ Requires infrastructure expertise

**Use Cases**:
- Enterprise production deployments
- Public-facing APIs
- High-scale operations
- Advanced security requirements

---

## Migration Path

**Typical progression**:

1. **Start Local** 🏠
   - Learn agent patterns
   - Develop workflows
   - Test with sample data

2. **Deploy to AI Foundry** 🚀
   - Publish agents to Azure
   - Test production patterns
   - Validate with real scenarios

3. **Full Azure Deployment** ☁️
   - Deploy infrastructure
   - Migrate to Cosmos DB
   - Scale to production

---

## Code Comparison

### Agent Execution

**Local**:
```python
# Agent created and run locally
quote_agent = QuoteAgent(model=azure_client)
quote = await quote_agent.run(customer_data)
```

**AI Foundry**:
```python
# Agent called via REST API
response = await foundry_client.call_agent(
    agent_name="frontier-quote-agent",
    message=customer_data,
    response_format=Quote
)
quote = Quote.model_validate_json(response)
```

**Azure Deployed**:
```python
# API call to deployed service
response = await api_client.post(
    "https://frontier-api.azurecontainerapps.io/quote",
    json={"customer_data": customer_data}
)
quote = Quote(**response.json())
```

### Data Storage

**Local & AI Foundry** (currently):
```python
# CSV file storage
with open("data/policies.csv", "a") as f:
    writer = csv.DictWriter(f, fieldnames=...)
    writer.writerow(policy_data)
```

**Azure Deployed**:
```python
# Cosmos DB storage
from azure.cosmos import CosmosClient
container.upsert_item(policy_data)
```

---

## Choosing an Approach

**Choose 🚀 AI Foundry if you want**:
- Quick production deployment
- Managed agents in Azure
- No container complexity
- Built-in monitoring

**Choose 🏠 Local if you want**:
- Fastest setup
- Complete code control
- Local development
- Learning/demos

**Choose ☁️ Azure if you need**:
- Enterprise production
- Cosmos DB
- Public APIs
- Maximum scale

---

## All Three Work Together!

All implementations use:
- ✅ Same Pydantic models (`frontier_insurance/models.py`)
- ✅ Same business logic and agent prompts
- ✅ Same Azure OpenAI endpoints
- ✅ DevUI debugging support

You can develop locally, test with AI Foundry, and deploy to full Azure using the same core code!

---

**Last Updated**: November 21, 2025  
**Version**: 1.1.0
