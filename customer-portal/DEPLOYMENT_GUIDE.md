# Customer Portal - Azure Deployment Guide

## Overview
This guide covers deploying the Frontier Insurance customer portal to Azure Static Web Apps and connecting it to your Azure Functions backend APIs.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Customer Browser                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│          Azure Static Web App (Customer Portal)              │
│  - React + TypeScript + Vite                                 │
│  - Tailwind CSS + Radix UI                                   │
│  - Client-side routing                                       │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTPS/REST
                       ▼
┌─────────────────────────────────────────────────────────────┐
│          Azure Functions (API Layer)                         │
│  - /api/quotes/generate (POST)                               │
│  - /api/claims/process (POST)                                │
│  - /api/workflows/{id} (GET)                                 │
│  - /api/workflows/{id}/steps (GET)                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│          AI Foundry Agents + Cosmos DB                       │
│  - Quote Agent, Underwriting, Pricing                        │
│  - Claims Intake, Fraud Detection, Adjuster                  │
└─────────────────────────────────────────────────────────────┘
```

## Prerequisites

1. **Azure Subscription** with permissions to create resources
2. **Azure CLI** installed and logged in
3. **Node.js** 18+ and npm
4. **Backend deployed** - Run `.\infrastructure\deploy.sh dev` first
5. **PowerShell 7+** (for deployment scripts)

## Quick Deployment

### First-Time Deployment

```powershell
# Deploy complete infrastructure (if not already done)
.\infrastructure\deploy.sh dev

# Deploy customer portal
.\infrastructure\deploy-portal.ps1 -Environment dev
```

### Incremental Updates (Fast!)

```powershell
# Update only changed components
.\infrastructure\update-deployment.ps1 -Environment dev

# Update only portal
.\infrastructure\update-deployment.ps1 -Environment dev -Components portal

# Update only Azure Functions
.\infrastructure\update-deployment.ps1 -Environment dev -Components functions

# Force update even if no changes detected
.\infrastructure\update-deployment.ps1 -Environment dev -Force
```

## Step-by-Step Deployment

### 1. Configure Environment

Copy the environment template:

```powershell
cd customer-portal
copy .env.production.template .env.production
```

The deployment script will automatically populate the Azure API URL.

### 2. Build the Portal

```powershell
cd customer-portal
npm install
npm run build
```

This creates an optimized production bundle in `dist/`.

### 3. Deploy to Azure

```powershell
# Automatic deployment (recommended)
.\infrastructure\deploy-portal.ps1 -Environment dev

# Manual deployment
az staticwebapp create \
  --name frontier-portal-dev \
  --resource-group <your-rg> \
  --source ./customer-portal \
  --location westus2 \
  --branch main \
  --app-location customer-portal \
  --output-location dist \
  --sku Free
```

### 4. Configure CORS

The deployment script automatically configures CORS. To manually configure:

```powershell
$functionAppName = "frontier-func-dev"
$portalUrl = "https://frontier-portal-dev.azurestaticapps.net"

az functionapp cors add \
  --name $functionAppName \
  --resource-group <your-rg> \
  --allowed-origins $portalUrl
```

### 5. Test the Deployment

Visit your portal URL (shown in deployment output):
```
https://frontier-portal-dev.azurestaticapps.net
```

Test the flows:
1. **Dashboard** - Should load without errors
2. **Get Quote** - Fill form and submit
3. **File Claim** - Submit a claim
4. **View Results** - Check AI agent outputs

## Deployment Optimization

### Smart Incremental Updates

The deployment system tracks file hashes to avoid unnecessary re-deployments:

```powershell
# Only deploys if files changed
.\infrastructure\update-deployment.ps1 -Environment dev
```

**Hash cache** stored in `customer-portal/.deploy-cache.json`:
```json
{
  "portal": "a1b2c3d4...",
  "functions": "e5f6g7h8...",
  "LastUpdate": "2025-11-24T13:00:00Z",
  "Environment": "dev"
}
```

### RBAC Auto-Configuration

RBAC permissions are maintained across deployments:

- ✅ Cosmos DB access for Function App
- ✅ Key Vault access for Function App
- ✅ CORS configuration for Static Web App
- ✅ Managed Identity assignments

Skip RBAC if already configured:
```powershell
.\infrastructure\deploy-portal.ps1 -Environment dev -SkipRBAC
```

### Build Caching

Skip rebuild if files haven't changed:
```powershell
.\infrastructure\deploy-portal.ps1 -Environment dev -SkipBuild
```

## Environment Management

### Development
```powershell
.\infrastructure\deploy-portal.ps1 -Environment dev
```
- Free SKU Static Web App
- Development configuration
- Debug logging enabled

### Staging
```powershell
.\infrastructure\deploy-portal.ps1 -Environment staging
```
- Standard SKU with custom domain support
- Production-like configuration
- Testing environment

### Production
```powershell
.\infrastructure\deploy-portal.ps1 -Environment prod
```
- Standard SKU with CDN
- Production configuration
- Monitoring and alerts enabled

## Configuration

### Environment Variables

The portal uses these environment variables (auto-configured):

| Variable | Description | Example |
|----------|-------------|---------|
| `VITE_API_MODE` | API mode (mock/azure) | `azure` |
| `VITE_AZURE_API_URL` | Azure Functions URL | `https://frontier-func-dev.azurewebsites.net` |
| `VITE_APPINSIGHTS_CONNECTION_STRING` | Application Insights | `InstrumentationKey=...` |

### API Endpoints

The portal expects these endpoints from Azure Functions:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/quotes/generate` | POST | Generate insurance quote |
| `/api/claims/process` | POST | Process FNOL claim |
| `/api/workflows/{id}` | GET | Get workflow status |
| `/api/workflows/{id}/steps` | GET | Get workflow steps |
| `/api/customer/policies` | GET | Get customer policies |
| `/api/customer/claims` | GET | Get customer claims |

## Monitoring

### Application Insights

View portal telemetry:
```powershell
$appInsightsName = "frontier-insights-dev"
az monitor app-insights component show \
  --app $appInsightsName \
  --resource-group <your-rg>
```

### Deployment Logs

View Static Web App deployment logs:
```powershell
az staticwebapp show \
  --name frontier-portal-dev \
  --resource-group <your-rg> \
  --query "properties.defaultHostname"
```

### Health Checks

The deployment script automatically tests:
- ✅ Portal accessibility (HTTP 200)
- ✅ API endpoint connectivity
- ✅ CORS configuration

## Troubleshooting

### Portal Not Loading

**Symptom:** Blank page or 404 error

**Solution:**
```powershell
# Check deployment status
az staticwebapp show --name frontier-portal-dev --resource-group <your-rg>

# Redeploy
.\infrastructure\deploy-portal.ps1 -Environment dev -Force
```

### API Calls Failing

**Symptom:** Network errors in browser console

**Solutions:**

1. **Check CORS:**
```powershell
az functionapp cors show --name frontier-func-dev --resource-group <your-rg>
```

2. **Verify API URL in environment:**
```powershell
cat customer-portal\.env.production
```

3. **Test API directly:**
```powershell
curl https://frontier-func-dev.azurewebsites.net/api/health
```

### RBAC Permissions Missing

**Symptom:** 403 Forbidden from Cosmos DB

**Solution:**
```powershell
# Run RBAC configuration manually
.\infrastructure\grant-cosmos-access.sh
```

### Build Failures

**Symptom:** `npm run build` fails

**Solutions:**

1. **Clear cache:**
```powershell
cd customer-portal
rm -rf node_modules package-lock.json dist
npm install
npm run build
```

2. **Check Node version:**
```powershell
node --version  # Should be 18+
```

## Cost Optimization

### Free Tier (Development)

```
Azure Static Web App (Free): $0/month
- 100 GB bandwidth
- Custom domains (1)
- SSL certificates
```

### Standard Tier (Production)

```
Azure Static Web App (Standard): $9/month
- Unlimited bandwidth
- Custom domains (unlimited)
- Staging environments
- Authentication
```

### Total Monthly Cost Estimate

| Component | Dev | Prod |
|-----------|-----|------|
| Static Web App | Free | $9 |
| Azure Functions | $0-20 | $50-200 |
| Cosmos DB | $25 | $100+ |
| Storage | $1 | $5 |
| **Total** | **$26-46** | **$164-314** |

## Custom Domain Setup

### 1. Add Custom Domain

```powershell
az staticwebapp hostname set \
  --name frontier-portal-prod \
  --resource-group <your-rg> \
  --hostname www.frontierinsurance.com
```

### 2. Configure DNS

Add CNAME record:
```
www.frontierinsurance.com -> frontier-portal-prod.azurestaticapps.net
```

### 3. Verify SSL

SSL certificate is automatically provisioned by Azure.

## CI/CD Integration

### GitHub Actions (Recommended)

The deployment creates a GitHub Actions workflow:

```yaml
name: Deploy Customer Portal

on:
  push:
    branches: [main]
    paths:
      - 'customer-portal/**'

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Build and Deploy
        uses: Azure/static-web-apps-deploy@v1
        with:
          azure_static_web_apps_api_token: ${{ secrets.AZURE_STATIC_WEB_APPS_API_TOKEN }}
          repo_token: ${{ secrets.GITHUB_TOKEN }}
          action: "upload"
          app_location: "/customer-portal"
          output_location: "dist"
```

### Azure DevOps

Use the provided deployment script in pipeline:

```yaml
steps:
  - task: PowerShell@2
    inputs:
      filePath: 'infrastructure/deploy-portal.ps1'
      arguments: '-Environment prod'
```

## Security

### Authentication (Optional)

Enable Azure AD authentication:

```powershell
az staticwebapp identity assign \
  --name frontier-portal-prod \
  --resource-group <your-rg>

az staticwebapp identity federate \
  --name frontier-portal-prod \
  --resource-group <your-rg> \
  --identity-provider-type GitHub \
  --subject "repo:YOUR_ORG/YOUR_REPO:ref:refs/heads/main"
```

### API Key Management

Function App keys are automatically managed. To rotate:

```powershell
az functionapp keys renew \
  --name frontier-func-prod \
  --resource-group <your-rg> \
  --key-type functionKeys \
  --key-name default
```

## Next Steps

1. ✅ **Monitor Usage** - Check Application Insights dashboards
2. ✅ **Setup Alerts** - Configure alerts for errors and performance
3. ✅ **Custom Domain** - Add your company domain
4. ✅ **Authentication** - Enable user authentication if needed
5. ✅ **CI/CD** - Setup automated deployments
6. ✅ **Backup** - Configure backup policies for Cosmos DB

## Support

For issues or questions:
1. Check deployment logs: `customer-portal/.deployment-info.json`
2. Review Azure Portal for resource status
3. Check Application Insights for errors
4. Run diagnostics: `.\infrastructure\update-deployment.ps1 -Environment dev -Force`
