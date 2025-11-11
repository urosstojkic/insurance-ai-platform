# Frontier Insurance - Complete Deployment Guide

## Prerequisites

### Required Tools
- **Azure CLI**: `brew install azure-cli` or [Download](https://docs.microsoft.com/cli/azure/install-azure-cli)
- **Python 3.10+**: `python --version` should show 3.10 or higher
- **Azure Functions Core Tools**: `npm install -g azure-functions-core-tools@4`
- **Git**: For cloning and version control

### Required Azure Resources
- **Azure Subscription**: Active subscription with Contributor or Owner role
- **Azure OpenAI**: Deployed Azure OpenAI service with GPT-4 model

### Recommended Tools
- **VS Code**: With Azure Functions extension
- **Postman**: For API testing
- **Azure Storage Explorer**: For managing blob storage

## Step-by-Step Deployment

### 1. Clone Repository

```bash
git clone https://github.com/urstojki_microsoft/insurance-ai-platform.git
cd insurance-ai-platform
```

### 2. Set Up Local Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
nano .env  # Edit with your Azure OpenAI credentials
```

**.env file**:
```bash
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-10-21
```

### 3. Test Local Workflows

```bash
# Test that everything works locally
devui . --port 8080

# Open browser to http://localhost:8080
# Try "Frontier Insurance - New Business" workflow
```

### 4. Deploy Azure Infrastructure

```bash
# Login to Azure
az login

# List subscriptions and select one
az account list --output table
az account set --subscription "<subscription-name-or-id>"

# Deploy infrastructure (this takes 10-15 minutes)
./infrastructure/deploy.sh dev westus2 frontier

# Note: Save the outputs - you'll need them!
```

**Expected Output**:
```
=========================================
DEPLOYMENT SUMMARY
=========================================
Resource Group: frontier-insurance-dev-rg
Cosmos DB Endpoint: https://frontier-cosmos-xyz.documents.azure.com:443/
Storage Account: frontierstoragexyz
Key Vault: https://frontier-kv-xyz.vault.azure.net/
Function App: frontier-func-dev
=========================================
```

### 5. Configure Secrets in Key Vault

```bash
# Get Key Vault name from deployment output
KEY_VAULT_NAME="frontier-kv-xyz"  # Replace with your actual name

# Set Azure OpenAI credentials
az keyvault secret set \
  --vault-name $KEY_VAULT_NAME \
  --name "AzureOpenAIKey" \
  --value "<your-api-key>"

az keyvault secret set \
  --vault-name $KEY_VAULT_NAME \
  --name "AzureOpenAIEndpoint" \
  --value "https://your-resource.openai.azure.com/"

# Get Cosmos DB key
COSMOS_ACCOUNT="frontier-cosmos-xyz"  # Replace with your actual name
RESOURCE_GROUP="frontier-insurance-dev-rg"
COSMOS_KEY=$(az cosmosdb keys list \
  --name $COSMOS_ACCOUNT \
  --resource-group $RESOURCE_GROUP \
  --query primaryMasterKey -o tsv)

# Store Cosmos DB key
az keyvault secret set \
  --vault-name $KEY_VAULT_NAME \
  --name "CosmosDBKey" \
  --value "$COSMOS_KEY"

# Get Storage Account key
STORAGE_ACCOUNT="frontierstoragexyz"  # Replace with your actual name
STORAGE_KEY=$(az storage account keys list \
  --account-name $STORAGE_ACCOUNT \
  --resource-group $RESOURCE_GROUP \
  --query [0].value -o tsv)

# Store Storage key
az keyvault secret set \
  --vault-name $KEY_VAULT_NAME \
  --name "StorageAccountKey" \
  --value "$STORAGE_KEY"
```

### 6. Initialize Database

```bash
# Create initialization script
cat > infrastructure/scripts/initialize_database.py << 'EOF'
"""Initialize Cosmos DB with containers and seed data."""
import os
from azure.cosmos import CosmosClient
from dotenv import load_dotenv

load_dotenv('.env.azure')

# Get connection details
endpoint = os.getenv('COSMOS_DB_ENDPOINT')
key = os.getenv('COSMOS_DB_KEY')  # Retrieved from Key Vault
database_name = 'frontier-insurance'

# Create client
client = CosmosClient(endpoint, key)
database = client.create_database_if_not_exists(database_name)

print(f"✅ Database '{database_name}' ready")

# Containers are created by Bicep deployment
containers = ['customers', 'policies', 'claims', 'events', 
              'workflow_executions', 'workflow_steps', 'documents']

for container_name in containers:
    try:
        container = database.get_container_client(container_name)
        print(f"✅ Container '{container_name}' exists")
    except Exception as e:
        print(f"❌ Container '{container_name}' not found")

print("\n🎉 Database initialization complete!")
EOF

# Run initialization
python infrastructure/scripts/initialize_database.py
```

### 7. Deploy Azure Functions

```bash
# Navigate to functions directory
cd infrastructure/functions

# Install Python dependencies locally (for testing)
pip install -r requirements.txt

# Get Function App name from deployment
FUNCTION_APP_NAME="frontier-func-dev"  # Replace with your actual name

# Deploy functions
func azure functionapp publish $FUNCTION_APP_NAME --python

# Wait for deployment to complete
```

**Expected Output**:
```
Getting site publishing info...
Creating archive for current directory...
Uploading 1.2 MB...
Upload completed successfully.
Deployment successful.
Remote build succeeded!
Functions:
    new-business - [httpTrigger]
        Invoke url: https://frontier-func-dev.azurewebsites.net/api/new-business
    claims - [httpTrigger]
        Invoke url: https://frontier-func-dev.azurewebsites.net/api/claims
    health - [httpTrigger]
        Invoke url: https://frontier-func-dev.azurewebsites.net/api/health
```

### 8. Configure Function App Settings

```bash
# Configure Function App to use Key Vault references
az functionapp config appsettings set \
  --name $FUNCTION_APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --settings \
    "AZURE_OPENAI_KEY=@Microsoft.KeyVault(SecretUri=https://$KEY_VAULT_NAME.vault.azure.net/secrets/AzureOpenAIKey/)" \
    "AZURE_OPENAI_ENDPOINT=@Microsoft.KeyVault(SecretUri=https://$KEY_VAULT_NAME.vault.azure.net/secrets/AzureOpenAIEndpoint/)" \
    "COSMOS_DB_KEY=@Microsoft.KeyVault(SecretUri=https://$KEY_VAULT_NAME.vault.azure.net/secrets/CosmosDBKey/)"

# Grant Function App access to Key Vault
FUNCTION_PRINCIPAL_ID=$(az functionapp identity assign \
  --name $FUNCTION_APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --query principalId -o tsv)

az keyvault set-policy \
  --name $KEY_VAULT_NAME \
  --object-id $FUNCTION_PRINCIPAL_ID \
  --secret-permissions get list
```

### 9. Test API Endpoints

```bash
# Get Function App URL
FUNCTION_URL="https://$FUNCTION_APP_NAME.azurewebsites.net"

# Test health check (no auth required)
curl "$FUNCTION_URL/api/health"

# Expected response:
# {"status":"healthy","version":"2.0.0","timestamp":"2024-11-11T..."}

# Get function key for authenticated endpoints
FUNCTION_KEY=$(az functionapp function keys list \
  --name $FUNCTION_APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --function-name new-business \
  --query default -o tsv)

# Test new business endpoint
curl -X POST "$FUNCTION_URL/api/new-business?code=$FUNCTION_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Alice Johnson",
    "coverage_type": "Auto",
    "coverage_amount": 100000,
    "deductible": 1000
  }'

# Expected response:
# {
#   "success": true,
#   "policy_number": "POL-2025-001234",
#   "decision": "APPROVE",
#   "annual_premium": 1500,
#   ...
# }
```

### 10. Set Up Copilot Studio Integration

#### Step 10.1: Register Azure AD Application

```bash
# Create app registration for API authentication
az ad app create \
  --display-name "Frontier Insurance API" \
  --sign-in-audience AzureADMyOrg \
  --web-redirect-uris "https://global.consent.azure-apim.net/redirect"

# Note the Application (client) ID from output
APP_ID="<application-id-from-output>"

# Create client secret
az ad app credential reset \
  --id $APP_ID \
  --append

# Note the client secret from output
```

#### Step 10.2: Create Custom Connector in Copilot Studio

1. Go to https://copilotstudio.microsoft.com
2. Navigate to **Settings > Custom Connectors**
3. Click **+ New connector**
4. Choose **Import from OpenAPI**
5. Upload `infrastructure/api/openapi-spec.yaml`
6. Configure:
   - **Host**: `frontier-func-dev.azurewebsites.net`
   - **Base URL**: `/api`
7. Under **Security**:
   - Type: **OAuth 2.0**
   - Identity Provider: **Azure Active Directory**
   - Client ID: `<APP_ID from above>`
   - Client Secret: `<from Key Vault or note>`
   - Resource URL: `https://<function-app>.azurewebsites.net`
8. Click **Create connector**

#### Step 10.3: Add Actions to Copilot

1. In Copilot Studio, go to **Topics**
2. Create topic: **Process Insurance Application**
3. Add trigger phrases:
   - "Create insurance policy"
   - "New insurance application"
   - "Apply for coverage"
4. Add **Call an action** node
5. Select: **Frontier Insurance API > Create New Business**
6. Map variables:
   ```
   customer_name → {topic.customer_name}
   coverage_type → {topic.coverage_type}
   ```
7. Add **Message** node to show result
8. Save and test

### 11. Set Up Monitoring & Alerts

```bash
# Get Application Insights name
APP_INSIGHTS_NAME="frontier-insights-dev"

# Create alert for function errors
az monitor metrics alert create \
  --name "Function Errors Alert" \
  --resource-group $RESOURCE_GROUP \
  --scopes "/subscriptions/<sub-id>/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.Web/sites/$FUNCTION_APP_NAME" \
  --condition "count AggregatedErrorCount > 10" \
  --window-size 5m \
  --evaluation-frequency 1m \
  --description "Alert when function errors exceed 10 in 5 minutes"

# Create alert for high latency
az monitor metrics alert create \
  --name "Function Latency Alert" \
  --resource-group $RESOURCE_GROUP \
  --scopes "/subscriptions/<sub-id>/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.Web/sites/$FUNCTION_APP_NAME" \
  --condition "avg AverageResponseTime > 5000" \
  --window-size 5m \
  --evaluation-frequency 1m \
  --description "Alert when average response time exceeds 5 seconds"
```

### 12. Verify Deployment

```bash
# Run verification script
cat > verify_deployment.sh << 'EOF'
#!/bin/bash
echo "Verifying Frontier Insurance Deployment..."

# Check Resource Group
echo "✓ Checking Resource Group..."
az group show --name $RESOURCE_GROUP > /dev/null
echo "  ✅ Resource Group exists"

# Check Cosmos DB
echo "✓ Checking Cosmos DB..."
az cosmosdb show --name $COSMOS_ACCOUNT --resource-group $RESOURCE_GROUP > /dev/null
echo "  ✅ Cosmos DB exists"

# Check Storage Account
echo "✓ Checking Storage Account..."
az storage account show --name $STORAGE_ACCOUNT --resource-group $RESOURCE_GROUP > /dev/null
echo "  ✅ Storage Account exists"

# Check Function App
echo "✓ Checking Function App..."
az functionapp show --name $FUNCTION_APP_NAME --resource-group $RESOURCE_GROUP > /dev/null
echo "  ✅ Function App exists"

# Check API Health
echo "✓ Checking API Health..."
HEALTH_RESPONSE=$(curl -s https://$FUNCTION_APP_NAME.azurewebsites.net/api/health)
if echo $HEALTH_RESPONSE | grep -q "healthy"; then
    echo "  ✅ API is healthy"
else
    echo "  ❌ API health check failed"
fi

echo ""
echo "🎉 Deployment verification complete!"
EOF

chmod +x verify_deployment.sh
./verify_deployment.sh
```

## Post-Deployment

### Access Application Insights

```bash
# Open Application Insights in portal
az monitor app-insights component show \
  --app $APP_INSIGHTS_NAME \
  --resource-group $RESOURCE_GROUP \
  --query "appId" -o tsv

# Or via URL
echo "https://portal.azure.com/#resource/subscriptions/<sub-id>/resourceGroups/$RESOURCE_GROUP/providers/microsoft.insights/components/$APP_INSIGHTS_NAME/overview"
```

### View Function Logs

```bash
# Stream live logs
az webapp log tail \
  --name $FUNCTION_APP_NAME \
  --resource-group $RESOURCE_GROUP
```

### Access Cosmos DB Data Explorer

1. Go to Azure Portal
2. Navigate to Cosmos DB account
3. Click **Data Explorer**
4. Browse containers and query data

## Troubleshooting

### Issue: Function deployment fails

```bash
# Check function app status
az functionapp show --name $FUNCTION_APP_NAME --resource-group $RESOURCE_GROUP --query "state"

# Restart function app
az functionapp restart --name $FUNCTION_APP_NAME --resource-group $RESOURCE_GROUP
```

### Issue: API returns 401 Unauthorized

```bash
# Verify Key Vault access
az keyvault secret show --vault-name $KEY_VAULT_NAME --name "AzureOpenAIKey"

# Check Function App identity
az functionapp identity show --name $FUNCTION_APP_NAME --resource-group $RESOURCE_GROUP
```

### Issue: High Cosmos DB costs

```bash
# Check current RU/s
az cosmosdb sql database throughput show \
  --account-name $COSMOS_ACCOUNT \
  --resource-group $RESOURCE_GROUP \
  --name frontier-insurance

# Reduce to minimum (400 RU/s)
az cosmosdb sql container throughput update \
  --account-name $COSMOS_ACCOUNT \
  --resource-group $RESOURCE_GROUP \
  --database-name frontier-insurance \
  --name customers \
  --throughput 400
```

## Cleanup

To remove all deployed resources:

```bash
# Delete entire resource group (removes all resources)
az group delete --name $RESOURCE_GROUP --yes --no-wait

# This will delete:
# - Cosmos DB
# - Storage Account
# - Function App
# - Key Vault
# - Service Bus
# - Event Grid
# - Application Insights
# - All other resources
```

## Next Steps

1. ✅ Test API endpoints thoroughly
2. ✅ Configure monitoring alerts
3. ✅ Set up Copilot Studio integration
4. ⏭️ Run load testing
5. ⏭️ Configure CI/CD pipeline
6. ⏭️ Set up production environment
7. ⏭️ Document runbooks

---

**Deployment complete! 🎉**

Your Frontier Insurance platform is now running on Azure and ready for Copilot integration.
