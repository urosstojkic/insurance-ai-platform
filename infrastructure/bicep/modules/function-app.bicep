// Azure Function App Bicep Module
param functionAppName string
param location string
param storageAccountName string
param appInsightsInstrumentationKey string

@description('Function App runtime')
@allowed([
  'python'
  'node'
  'dotnet'
])
param runtime string = 'python'

@description('AI Foundry base URL for published agents')
param aiFundryBaseUrl string = 'https://uros-ai-foundry-demo-resource.services.ai.azure.com/api/projects/uros-ai-foundry-demo'

@description('Cosmos DB endpoint')
param cosmosDbEndpoint string = ''

@description('Cosmos DB database name')
param cosmosDbDatabaseName string = 'frontier-insurance'

resource appServicePlan 'Microsoft.Web/serverfarms@2022-09-01' = {
  name: '${functionAppName}-plan'
  location: location
  sku: {
    name: 'Y1'
    tier: 'Dynamic'
  }
  properties: {}
}

resource functionApp 'Microsoft.Web/sites@2022-09-01' = {
  name: functionAppName
  location: location
  kind: 'functionapp'
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    serverFarmId: appServicePlan.id
    siteConfig: {
      appSettings: [
        {
          name: 'AzureWebJobsStorage'
          value: 'DefaultEndpointsProtocol=https;AccountName=${storageAccountName};EndpointSuffix=${environment().suffixes.storage}'
        }
        {
          name: 'FUNCTIONS_EXTENSION_VERSION'
          value: '~4'
        }
        {
          name: 'FUNCTIONS_WORKER_RUNTIME'
          value: runtime
        }
        {
          name: 'APPINSIGHTS_INSTRUMENTATIONKEY'
          value: appInsightsInstrumentationKey
        }
        {
          name: 'APPLICATIONINSIGHTS_CONNECTION_STRING'
          value: 'InstrumentationKey=${appInsightsInstrumentationKey}'
        }
        {
          name: 'AI_FOUNDRY_BASE_URL'
          value: aiFundryBaseUrl
        }
        {
          name: 'COSMOS_DB_ENDPOINT'
          value: cosmosDbEndpoint
        }
        {
          name: 'COSMOS_DB_DATABASE'
          value: cosmosDbDatabaseName
        }
      ]
      pythonVersion: runtime == 'python' ? '3.11' : null
      nodeVersion: runtime == 'node' ? '~18' : null
      netFrameworkVersion: runtime == 'dotnet' ? 'v8.0' : null
    }
    httpsOnly: true
  }
}

output functionAppName string = functionApp.name
output functionAppId string = functionApp.id
output functionAppDefaultHostname string = functionApp.properties.defaultHostName
output functionAppIdentityPrincipalId string = functionApp.identity.principalId
