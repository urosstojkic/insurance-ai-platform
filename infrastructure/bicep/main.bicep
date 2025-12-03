// ================================================================
// Frontier Insurance - Main Bicep Template
// ================================================================
// This template deploys the complete Azure infrastructure for
// Frontier Insurance AI-Agent Native platform
// ================================================================

targetScope = 'subscription'

@description('Primary Azure region for deployment')
param location string = 'westus2'

@description('Environment name (dev, staging, prod)')
@allowed([
  'dev'
  'staging'
  'prod'
])
param environment string = 'dev'

@description('Unique prefix for all resource names')
param resourcePrefix string = 'frontier'

@description('Azure OpenAI deployment name for GPT-4')
param openAIDeploymentName string = 'gpt-4'

@description('Azure OpenAI API version')
param openAIApiVersion string = '2024-10-21'

@description('Enable Cosmos DB deployment')
param enableCosmosDB bool = true

@description('Enable Azure SQL deployment')
param enableAzureSQL bool = false

@description('Enable Application Insights')
param enableApplicationInsights bool = true

@description('Enable Azure Container Apps deployment')
param enableContainerApps bool = true

@description('Enable customer portal deployment (Azure Static Web Apps)')
param enableCustomerPortal bool = true

@description('Enable VNet integration and Private Endpoints')
param enablePrivateNetworking bool = true

@description('Static Web App SKU (Free or Standard)')
@allowed([
  'Free'
  'Standard'
])
param staticWebAppSku string = 'Free'

@description('Container image for the application')
param containerImage string = 'mcr.microsoft.com/azuredocs/containerapps-helloworld:latest'

@description('Container registry server')
param containerRegistry string = ''

@description('Container registry username')
param containerRegistryUsername string = ''

@description('Container registry password')
@secure()
param containerRegistryPassword string = ''

@description('AI Foundry base URL for published agents')
param aiFundryBaseUrl string = 'https://uros-ai-foundry-demo-resource.services.ai.azure.com/api/projects/uros-ai-foundry-demo'

// ================================================================
// Variables
// ================================================================

var uniqueSuffix = uniqueString(subscription().subscriptionId, resourcePrefix, environment)
var resourceGroupName = '${resourcePrefix}-insurance-${environment}-rg'

// Resource naming convention
var namingConvention = {
  cosmosAccount: '${resourcePrefix}-cosmos-${uniqueSuffix}'
  sqlServer: '${resourcePrefix}-sql-${uniqueSuffix}'
  sqlDatabase: 'frontier-insurance-${environment}'
  storageAccount: 'st${take(uniqueSuffix, 11)}${take(environment, 3)}'
  keyVault: 'kv-${take(uniqueSuffix, 13)}-${take(environment, 3)}'
  appInsights: '${resourcePrefix}-insights-${environment}'
  logAnalytics: '${resourcePrefix}-logs-${environment}'
  serviceBus: '${resourcePrefix}-sb-${uniqueSuffix}'
  eventGrid: '${resourcePrefix}-events-${environment}'
  functionApp: '${resourcePrefix}-func-${environment}'
  apiManagement: '${resourcePrefix}-apim-${environment}'
  containerAppsEnv: '${resourcePrefix}-cae-${environment}'
  containerApp: '${resourcePrefix}-app-${environment}'
  staticWebApp: '${resourcePrefix}-portal-${environment}'
  vnet: '${resourcePrefix}-vnet-${environment}'
}

// ================================================================
// Resource Group
// ================================================================

resource resourceGroup 'Microsoft.Resources/resourceGroups@2021-04-01' = {
  name: resourceGroupName
  location: location
  tags: {
    Environment: environment
    Project: 'Frontier Insurance'
    ManagedBy: 'Bicep'
  }
}

// ================================================================
// Modules
// ================================================================

// Virtual Network (for private connectivity)
module vnet 'modules/vnet.bicep' = if (enablePrivateNetworking) {
  scope: resourceGroup
  name: 'vnet-deployment'
  params: {
    vnetName: namingConvention.vnet
    location: location
    addressPrefix: '10.0.0.0/16'
    containerAppsSubnetPrefix: '10.0.0.0/23'
    privateEndpointsSubnetPrefix: '10.0.2.0/24'
  }
}

// Log Analytics Workspace (for Application Insights)
module logAnalytics 'modules/log-analytics.bicep' = if (enableApplicationInsights) {
  scope: resourceGroup
  name: 'log-analytics-deployment'
  params: {
    workspaceName: namingConvention.logAnalytics
    location: location
  }
}

// Application Insights
module applicationInsights 'modules/app-insights.bicep' = if (enableApplicationInsights) {
  scope: resourceGroup
  name: 'app-insights-deployment'
  params: {
    appInsightsName: namingConvention.appInsights
    location: location
    workspaceId: enableApplicationInsights ? logAnalytics.outputs.workspaceId : ''
  }
  dependsOn: [
    logAnalytics
  ]
}

// Azure Cosmos DB
module cosmosDB 'modules/cosmos-db.bicep' = if (enableCosmosDB) {
  scope: resourceGroup
  name: 'cosmos-db-deployment'
  params: {
    accountName: namingConvention.cosmosAccount
    location: location
    databaseName: 'frontier-insurance'
    publicNetworkAccess: enablePrivateNetworking ? 'Disabled' : 'Enabled'
    enablePrivateEndpoint: enablePrivateNetworking
    privateEndpointSubnetId: enablePrivateNetworking ? vnet.outputs.privateEndpointsSubnetId : ''
  }
  dependsOn: [
    vnet
  ]
}

// Azure SQL Database
module sqlDatabase 'modules/sql-database.bicep' = if (enableAzureSQL) {
  scope: resourceGroup
  name: 'sql-database-deployment'
  params: {
    serverName: namingConvention.sqlServer
    databaseName: namingConvention.sqlDatabase
    location: location
    administratorLogin: 'sqladmin'
  }
}

// Azure Storage Account (for documents, blobs)
module storageAccount 'modules/storage-account.bicep' = {
  scope: resourceGroup
  name: 'storage-deployment'
  params: {
    storageAccountName: namingConvention.storageAccount
    location: location
  }
}

// Azure Key Vault (for secrets)
module keyVault 'modules/key-vault.bicep' = {
  scope: resourceGroup
  name: 'key-vault-deployment'
  params: {
    keyVaultName: namingConvention.keyVault
    location: location
    tenantId: subscription().tenantId
  }
}

// Azure Service Bus (for messaging)
module serviceBus 'modules/service-bus.bicep' = {
  scope: resourceGroup
  name: 'service-bus-deployment'
  params: {
    namespaceName: namingConvention.serviceBus
    location: location
  }
}

// Azure Event Grid (for events)
module eventGrid 'modules/event-grid.bicep' = {
  scope: resourceGroup
  name: 'event-grid-deployment'
  params: {
    topicName: namingConvention.eventGrid
    location: location
  }
}

// Azure Functions (for workflow orchestration)
module functionApp 'modules/function-app.bicep' = {
  scope: resourceGroup
  name: 'function-app-deployment'
  params: {
    functionAppName: namingConvention.functionApp
    location: location
    storageAccountName: namingConvention.storageAccount
    appInsightsInstrumentationKey: enableApplicationInsights ? applicationInsights.outputs.instrumentationKey : ''
    aiFundryBaseUrl: aiFundryBaseUrl
    cosmosDbEndpoint: enableCosmosDB ? cosmosDB.outputs.endpoint : ''
    cosmosDbDatabaseName: 'frontier-insurance'
  }
  dependsOn: [
    storageAccount
    applicationInsights
  ]
}

// Azure Container Apps (for AI Agent workflows)
module containerApps 'modules/container-apps.bicep' = if (enableContainerApps) {
  scope: resourceGroup
  name: 'container-apps-deployment'
  params: {
    environmentName: namingConvention.containerAppsEnv
    containerAppName: namingConvention.containerApp
    location: location
    logAnalyticsWorkspaceId: enableApplicationInsights ? logAnalytics.outputs.workspaceId : ''
    applicationInsightsConnectionString: enableApplicationInsights ? applicationInsights.outputs.connectionString : ''
    keyVaultName: namingConvention.keyVault
    containerImage: containerImage
    containerRegistry: containerRegistry
    containerRegistryUsername: containerRegistryUsername
    containerRegistryPassword: containerRegistryPassword
    targetPort: 8000
    minReplicas: 1
    maxReplicas: 10
    aiFundryBaseUrl: aiFundryBaseUrl
    cosmosDbEndpoint: enableCosmosDB ? cosmosDB.outputs.endpoint : ''
    cosmosDbDatabaseName: 'frontier-insurance'
    enableVnetIntegration: enablePrivateNetworking
    infrastructureSubnetId: enablePrivateNetworking ? vnet.outputs.containerAppsSubnetId : ''
  }
  dependsOn: [
    keyVault
    vnet
  ]
}

// ================================================================
// Azure Static Web App (Customer Portal)
// ================================================================

module staticWebApp 'modules/static-web-app.bicep' = if (enableCustomerPortal) {
  scope: resourceGroup
  name: 'static-web-app-deployment'
  params: {
    staticWebAppName: namingConvention.staticWebApp
    location: location
    skuName: staticWebAppSku
  }
}

// ================================================================
// Outputs
// ================================================================

output resourceGroupName string = resourceGroup.name
output cosmosDBEndpoint string = enableCosmosDB ? cosmosDB!.outputs.endpoint : ''
output sqlServerFqdn string = enableAzureSQL ? sqlDatabase!.outputs.serverFqdn : ''
output staticWebAppUrl string = enableCustomerPortal ? staticWebApp!.outputs.staticWebAppUrl : ''
output staticWebAppName string = enableCustomerPortal ? staticWebApp!.outputs.staticWebAppName : ''
output storageAccountName string = storageAccount.outputs.storageAccountName
output keyVaultUri string = keyVault.outputs.keyVaultUri
output keyVaultName string = namingConvention.keyVault
output serviceBusNamespace string = serviceBus.outputs.namespaceName
output eventGridTopicEndpoint string = eventGrid.outputs.topicEndpoint
output functionAppName string = functionApp.outputs.functionAppName
output functionAppIdentityPrincipalId string = functionApp.outputs.functionAppIdentityPrincipalId
output applicationInsightsConnectionString string = enableApplicationInsights ? applicationInsights!.outputs.connectionString : ''
output containerAppUrl string = enableContainerApps ? containerApps!.outputs.containerAppUrl : ''
output containerAppFqdn string = enableContainerApps ? containerApps!.outputs.containerAppFqdn : ''
output containerAppIdentityPrincipalId string = enableContainerApps ? containerApps!.outputs.containerAppIdentityPrincipalId : ''
output vnetId string = enablePrivateNetworking ? vnet!.outputs.vnetId : ''
output vnetName string = enablePrivateNetworking ? vnet!.outputs.vnetName : ''

// ================================================================
// Deployment Instructions
// ================================================================

/*
DEPLOYMENT STEPS:

1. Login to Azure:
   az login

2. Set subscription:
   az account set --subscription "<your-subscription-id>"

3. Deploy infrastructure:
   az deployment sub create \
     --location westus2 \
     --template-file main.bicep \
     --parameters environment=dev resourcePrefix=frontier

4. Verify deployment:
   az deployment sub show \
     --name main \
     --query properties.outputs

5. Configure secrets in Key Vault:
   az keyvault secret set --vault-name <key-vault-name> --name "AzureOpenAIKey" --value "<your-key>"
   az keyvault secret set --vault-name <key-vault-name> --name "CosmosDBKey" --value "<cosmos-key>"

ESTIMATED COST (Dev Environment):
- Cosmos DB: ~$25-50/month (serverless or low RU/s)
- Azure SQL: ~$5-15/month (Basic tier)
- Storage Account: ~$1-5/month
- Key Vault: ~$1/month
- Service Bus: ~$10/month (Basic tier)
- Event Grid: ~$1/month (pay per event)
- Azure Functions: ~$0-20/month (consumption plan)
- Application Insights: ~$5-10/month
TOTAL: ~$50-120/month for dev environment

PRODUCTION SCALING:
- Increase Cosmos DB RU/s or use autoscale
- Upgrade SQL to Standard/Premium tier
- Use Azure Functions Premium plan for VNet integration
- Add CDN for document delivery
- Add API Management for API gateway
*/
