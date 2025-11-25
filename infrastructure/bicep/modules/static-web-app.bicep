// ================================================================
// Azure Static Web Apps - Customer Portal
// ================================================================

@description('Name of the Static Web App')
param staticWebAppName string

@description('Azure region for resources')
param location string = 'westus2'

@description('SKU name for Static Web App')
@allowed([
  'Free'
  'Standard'
])
param skuName string = 'Free'

@description('Tags for the resource')
param tags object = {
  Environment: 'Production'
  Project: 'Frontier Insurance'
  Component: 'Customer Portal'
}

// ================================================================
// Static Web App Resource
// ================================================================

resource staticWebApp 'Microsoft.Web/staticSites@2023-01-01' = {
  name: staticWebAppName
  location: location
  tags: tags
  sku: {
    name: skuName
    tier: skuName
  }
  properties: {
    // For manual CLI deployment, we don't need repository configuration
    stagingEnvironmentPolicy: 'Enabled'
    allowConfigFileUpdates: true
    provider: 'Custom' // Manual upload or CLI deployment
  }
}

// ================================================================
// Custom Domain (Optional)
// ================================================================

// Uncomment and configure if you have a custom domain
/*
resource customDomain 'Microsoft.Web/staticSites/customDomains@2023-01-01' = {
  parent: staticWebApp
  name: 'www.frontierinsurance.com'
  properties: {}
}
*/

// ================================================================
// Outputs
// ================================================================

output staticWebAppId string = staticWebApp.id
output staticWebAppName string = staticWebApp.name
output defaultHostname string = staticWebApp.properties.defaultHostname
output staticWebAppUrl string = 'https://${staticWebApp.properties.defaultHostname}'

// Note: Deployment token should be retrieved separately using:
// az staticwebapp secrets list --name <name> --resource-group <rg> --query properties.apiKey
