// Azure Cosmos DB Bicep Module
param accountName string
param location string
param databaseName string

@description('Cosmos DB consistency level')
@allowed([
  'Eventual'
  'Session'
  'Strong'
  'ConsistentPrefix'
  'BoundedStaleness'
])
param consistencyLevel string = 'Session'

resource cosmosAccount 'Microsoft.DocumentDB/databaseAccounts@2023-04-15' = {
  name: accountName
  location: location
  kind: 'GlobalDocumentDB'
  properties: {
    databaseAccountOfferType: 'Standard'
    consistencyPolicy: {
      defaultConsistencyLevel: consistencyLevel
    }
    locations: [
      {
        locationName: location
        failoverPriority: 0
        isZoneRedundant: false
      }
    ]
    enableAutomaticFailover: false
    enableMultipleWriteLocations: false
  }
}

resource database 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases@2023-04-15' = {
  parent: cosmosAccount
  name: databaseName
  properties: {
    resource: {
      id: databaseName
    }
  }
}

// Create containers
var containers = [
  { name: 'customers', partitionKey: '/customer_id', throughput: 400 }
  { name: 'policies', partitionKey: '/customer_id', throughput: 400 }
  { name: 'claims', partitionKey: '/policy_id', throughput: 400 }
  { name: 'events', partitionKey: '/event_category', throughput: 400 }
  { name: 'workflow_executions', partitionKey: '/workflow_name', throughput: 400 }
  { name: 'workflow_steps', partitionKey: '/execution_id', throughput: 400 }
  { name: 'documents', partitionKey: '/related_entity_type', throughput: 400 }
]

resource container 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers@2023-04-15' = [for item in containers: {
  parent: database
  name: item.name
  properties: {
    resource: {
      id: item.name
      partitionKey: {
        paths: [
          item.partitionKey
        ]
        kind: 'Hash'
      }
      indexingPolicy: {
        indexingMode: 'consistent'
        automatic: true
        includedPaths: [
          {
            path: '/*'
          }
        ]
      }
    }
    options: {
      throughput: item.throughput
    }
  }
}]

output endpoint string = cosmosAccount.properties.documentEndpoint
output accountName string = cosmosAccount.name
output databaseName string = database.name
