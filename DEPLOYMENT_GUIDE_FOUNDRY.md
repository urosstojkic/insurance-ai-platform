# Azure Deployment Guide - AI Foundry Integration

## Summary of Changes

The Bicep templates have been updated to support AI Foundry published agents integration:

### Updated Files

1. **`infrastructure/bicep/main.bicep`**
   - ✅ Added `aiFundryBaseUrl` parameter (default: your Sweden AI Foundry project)
   - ✅ Passes AI Foundry URL to Container Apps and Function App
   - ✅ Passes Cosmos DB endpoint to both modules
   - ✅ Added function app managed identity output

2. **`infrastructure/bicep/modules/container-apps.bicep`**
   - ✅ Added `AI_FOUNDRY_BASE_URL` environment variable
   - ✅ Added `COSMOS_DB_ENDPOINT` environment variable
   - ✅ Added `COSMOS_DB_DATABASE` environment variable
   - ✅ System-Assigned Managed Identity already configured

3. **`infrastructure/bicep/modules/function-app.bicep`**
   - ✅ Added `AI_FOUNDRY_BASE_URL` app setting
   - ✅ Added `COSMOS_DB_ENDPOINT` app setting
   - ✅ Added `COSMOS_DB_DATABASE` app setting
   - ✅ Enabled System-Assigned Managed Identity
   - ✅ Added identity principal ID output

## Environment Variables Set

When you deploy, these environment variables will be automatically configured:

```bash
AI_FOUNDRY_BASE_URL=https://uros-ai-foundry-demo-resource.services.ai.azure.com/api/projects/uros-ai-foundry-demo
COSMOS_DB_ENDPOINT=https://{cosmos-account}.documents.azure.com:443/
COSMOS_DB_DATABASE=frontier-insurance
```

## Deployment Steps

### 1. Verify Prerequisites

```powershell
# Ensure logged in to Azure
az login

# Set the correct subscription
az account set --subscription "your-subscription-id"

# Verify subscription
az account show
```

### 2. Deploy Infrastructure

```powershell
# Navigate to infrastructure directory
cd infrastructure

# Option A: Use the deployment script (recommended)
./deploy.sh dev westus2 frontier

# Option B: Deploy directly with Bicep
az deployment sub create `
  --location westus2 `
  --template-file bicep/main.bicep `
  --parameters environment=dev resourcePrefix=frontier
```

### 3. Capture Deployment Outputs

After deployment completes, capture the outputs:

```powershell
# Get all outputs
az deployment sub show `
  --name main `
  --query properties.outputs `
  --output json

# Save specific values
$FUNCTION_APP_NAME = az deployment sub show --name main --query properties.outputs.functionAppName.value -o tsv
$CONTAINER_APP_URL = az deployment sub show --name main --query properties.outputs.containerAppUrl.value -o tsv
$FUNCTION_APP_IDENTITY = az deployment sub show --name main --query properties.outputs.functionAppIdentityPrincipalId.value -o tsv
$CONTAINER_APP_IDENTITY = az deployment sub show --name main --query properties.outputs.containerAppIdentityPrincipalId.value -o tsv
$COSMOS_ENDPOINT = az deployment sub show --name main --query properties.outputs.cosmosDBEndpoint.value -o tsv

# Display
Write-Host "Function App: $FUNCTION_APP_NAME"
Write-Host "Container App URL: $CONTAINER_APP_URL"
Write-Host "Function App Identity: $FUNCTION_APP_IDENTITY"
Write-Host "Container App Identity: $CONTAINER_APP_IDENTITY"
Write-Host "Cosmos DB Endpoint: $COSMOS_ENDPOINT"
```

### 4. Grant AI Foundry Access to Managed Identities

**CRITICAL STEP**: Your deployed apps need permission to call AI Foundry agents.

#### Option A: Via Azure Portal

1. Go to Azure Portal → AI Foundry project
2. Navigate to **Access control (IAM)**
3. Click **Add role assignment**
4. Select role: **Cognitive Services OpenAI User** or **Cognitive Services User**
5. Assign access to: **Managed Identity**
6. Select both identities:
   - Function App managed identity
   - Container App managed identity
7. Click **Save**

#### Option B: Via Azure CLI

```powershell
# Get AI Foundry resource details
$AI_FOUNDRY_RESOURCE_ID = "/subscriptions/{subscription-id}/resourceGroups/{rg-name}/providers/Microsoft.CognitiveServices/accounts/{ai-foundry-name}"

# Grant access to Function App identity
az role assignment create `
  --role "Cognitive Services OpenAI User" `
  --assignee-object-id $FUNCTION_APP_IDENTITY `
  --assignee-principal-type ServicePrincipal `
  --scope $AI_FOUNDRY_RESOURCE_ID

# Grant access to Container App identity
az role assignment create `
  --role "Cognitive Services OpenAI User" `
  --assignee-object-id $CONTAINER_APP_IDENTITY `
  --assignee-principal-type ServicePrincipal `
  --scope $AI_FOUNDRY_RESOURCE_ID

Write-Host "✅ Managed identities granted AI Foundry access"
```

### 5. Grant Cosmos DB Access to Managed Identities

```powershell
# Use the existing RBAC scripts
cd infrastructure

# Grant access to Function App
./grant-cosmos-access.sh $FUNCTION_APP_IDENTITY

# Grant access to Container App
./grant-cosmos-access.sh $CONTAINER_APP_IDENTITY
```

Or manually:

```powershell
# Assign Cosmos DB Data Contributor role
az cosmosdb sql role assignment create `
  --account-name {cosmos-account-name} `
  --resource-group {resource-group-name} `
  --role-definition-name "Cosmos DB Built-in Data Contributor" `
  --principal-id $FUNCTION_APP_IDENTITY `
  --scope "/"

az cosmosdb sql role assignment create `
  --account-name {cosmos-account-name} `
  --resource-group {resource-group-name} `
  --role-definition-name "Cosmos DB Built-in Data Contributor" `
  --principal-id $CONTAINER_APP_IDENTITY `
  --scope "/"
```

### 6. Verify Configuration

```powershell
# Check Function App environment variables
az functionapp config appsettings list `
  --name $FUNCTION_APP_NAME `
  --resource-group {resource-group-name} `
  --query "[?name=='AI_FOUNDRY_BASE_URL' || name=='COSMOS_DB_ENDPOINT']"

# Check Container App environment variables
az containerapp show `
  --name {container-app-name} `
  --resource-group {resource-group-name} `
  --query "properties.template.containers[0].env[?name=='AI_FOUNDRY_BASE_URL' || name=='COSMOS_DB_ENDPOINT']"
```

### 7. Test Deployed APIs

```powershell
# Test Function App
curl.exe -X POST "https://$FUNCTION_APP_NAME.azurewebsites.net/api/health"

# Test Container App
curl.exe -X POST "$CONTAINER_APP_URL/api/claims/process" `
  -H "Content-Type: application/json" `
  -d '{
    "description": "Test claim from deployed API",
    "policy_number": "POL-TEST-001",
    "customer_name": "Test User"
  }'
```

## Important Notes

### Authentication Flow

```
Azure Deployment (Container App / Function App)
    │
    ├─> Uses System-Assigned Managed Identity
    │
    ├─> Authenticates to AI Foundry
    │   └─> ChainedTokenCredential automatically uses Managed Identity
    │   └─> Requires "Cognitive Services OpenAI User" role
    │
    └─> Authenticates to Cosmos DB
        └─> Uses Managed Identity with RBAC
        └─> Requires "Cosmos DB Data Contributor" role
```

### No Code Changes Needed

The `ChainedTokenCredential` in the code automatically handles both scenarios:

- **Local Development**: Uses `AzureCliCredential` (from `az login`)
- **Azure Deployment**: Uses `ManagedIdentityCredential` (automatically)

```python
# This works in both environments!
ai_foundry_credential = ChainedTokenCredential(
    AzureCliCredential(),
    AzureDeveloperCliCredential()
)
```

In Azure, it will automatically fall through to the managed identity when CLI credentials aren't available.

### Default AI Foundry URL

The default URL is hardcoded in the Bicep template:

```bicep
param aiFundryBaseUrl string = 'https://uros-ai-foundry-demo-resource.services.ai.azure.com/api/projects/uros-ai-foundry-demo'
```

To override during deployment:

```powershell
az deployment sub create `
  --location westus2 `
  --template-file bicep/main.bicep `
  --parameters environment=dev resourcePrefix=frontier `
  --parameters aiFundryBaseUrl='https://your-custom-ai-foundry-url.ai.azure.com/api/projects/your-project'
```

## Troubleshooting

### Issue: 401 Unauthorized from AI Foundry

**Cause**: Managed identity not granted access to AI Foundry

**Fix**:
1. Verify managed identity exists:
   ```powershell
   az functionapp identity show --name $FUNCTION_APP_NAME --resource-group {rg}
   ```
2. Grant Cognitive Services role (see step 4 above)
3. Wait 5-10 minutes for propagation

### Issue: 403 Forbidden from Cosmos DB

**Cause**: Managed identity not granted access to Cosmos DB

**Fix**:
1. Run Cosmos RBAC scripts (step 5 above)
2. Verify role assignment:
   ```powershell
   az cosmosdb sql role assignment list `
     --account-name {cosmos-account} `
     --resource-group {rg}
   ```

### Issue: AI_FOUNDRY_BASE_URL not found

**Cause**: Environment variable not set correctly

**Fix**:
1. Check deployment outputs
2. Manually set if needed:
   ```powershell
   az functionapp config appsettings set `
     --name $FUNCTION_APP_NAME `
     --resource-group {rg} `
     --settings AI_FOUNDRY_BASE_URL='https://...'
   ```

### Issue: Workflow times out

**Cause**: AI Foundry agents taking too long (cross-region latency)

**Fix**:
1. Increase timeout in `foundry_client.py` (currently 120s)
2. Monitor Application Insights for slow requests
3. Consider moving resources closer to AI Foundry region

## Monitoring

### Application Insights Queries

```kusto
// Track AI Foundry agent calls
traces
| where message contains "Calling AI Foundry agent"
| project timestamp, message, customDimensions
| order by timestamp desc

// Find slow workflows
requests
| where url contains "/api/claims/process" or url contains "/api/quotes/generate"
| where duration > 30000  // >30 seconds
| summarize count(), avg(duration) by name
| order by avg_duration desc

// Track errors
exceptions
| where outerMessage contains "AI Foundry" or outerMessage contains "Cosmos DB"
| project timestamp, outerMessage, customDimensions
| order by timestamp desc
```

### Health Check

```powershell
# Continuous monitoring
while ($true) {
  $response = curl.exe "$CONTAINER_APP_URL/health" -s | ConvertFrom-Json
  Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Status: $($response.status)"
  Start-Sleep -Seconds 30
}
```

## Rollback Plan

If issues occur after deployment:

1. **Disable AI Foundry integration** (temporary):
   ```powershell
   # Remove AI_FOUNDRY_BASE_URL to fall back to local agents
   az functionapp config appsettings delete `
     --name $FUNCTION_APP_NAME `
     --resource-group {rg} `
     --setting-names AI_FOUNDRY_BASE_URL
   ```

2. **Redeploy previous version**:
   ```powershell
   git checkout {previous-commit}
   ./deploy.sh dev westus2 frontier
   ```

3. **Monitor Application Insights** for specific errors

## Next Steps After Deployment

1. ✅ Test both workflows (claims + new business)
2. ✅ Verify Cosmos DB writes
3. ✅ Check Application Insights for errors
4. ✅ Monitor execution times
5. ✅ Set up alerts for failures
6. ✅ Document production URLs
7. ✅ Update API documentation
8. ✅ Notify stakeholders

## Questions?

- Deployment fails? Check Azure Activity Log
- Permissions issues? Verify managed identity role assignments
- Slow performance? Check Application Insights duration metrics
- Need help? Check logs in Application Insights → Logs
