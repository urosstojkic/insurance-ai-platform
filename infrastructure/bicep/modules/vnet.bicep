// ================================================================
// Virtual Network Module for Private Connectivity
// ================================================================

@description('Name of the Virtual Network')
param vnetName string

@description('Azure region for resources')
param location string

@description('Address space for the VNet')
param addressPrefix string = '10.0.0.0/16'

@description('Subnet for Container Apps infrastructure')
param containerAppsSubnetPrefix string = '10.0.0.0/23'

@description('Subnet for Private Endpoints')
param privateEndpointsSubnetPrefix string = '10.0.2.0/24'

// ================================================================
// Virtual Network
// ================================================================

resource vnet 'Microsoft.Network/virtualNetworks@2023-05-01' = {
  name: vnetName
  location: location
  properties: {
    addressSpace: {
      addressPrefixes: [
        addressPrefix
      ]
    }
    subnets: [
      {
        name: 'container-apps-subnet'
        properties: {
          addressPrefix: containerAppsSubnetPrefix
          delegations: []
          privateEndpointNetworkPolicies: 'Disabled'
          privateLinkServiceNetworkPolicies: 'Enabled'
        }
      }
      {
        name: 'private-endpoints-subnet'
        properties: {
          addressPrefix: privateEndpointsSubnetPrefix
          privateEndpointNetworkPolicies: 'Disabled'
          privateLinkServiceNetworkPolicies: 'Enabled'
        }
      }
    ]
  }
}

// ================================================================
// Outputs
// ================================================================

output vnetId string = vnet.id
output vnetName string = vnet.name
output containerAppsSubnetId string = vnet.properties.subnets[0].id
output privateEndpointsSubnetId string = vnet.properties.subnets[1].id
