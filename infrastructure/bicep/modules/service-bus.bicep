// Azure Service Bus Bicep Module
param namespaceName string
param location string

@description('Service Bus SKU')
@allowed([
  'Basic'
  'Standard'
  'Premium'
])
param sku string = 'Standard'

resource serviceBusNamespace 'Microsoft.ServiceBus/namespaces@2022-10-01-preview' = {
  name: namespaceName
  location: location
  sku: {
    name: sku
  }
  properties: {}
}

// Create queues
var queues = [
  'new-business-queue'
  'claims-queue'
  'underwriting-queue'
  'fraud-detection-queue'
  'payment-queue'
]

resource queue 'Microsoft.ServiceBus/namespaces/queues@2022-10-01-preview' = [for queueName in queues: {
  parent: serviceBusNamespace
  name: queueName
  properties: {
    lockDuration: 'PT5M'
    maxSizeInMegabytes: 1024
    requiresDuplicateDetection: false
    requiresSession: false
    deadLetteringOnMessageExpiration: true
    maxDeliveryCount: 10
  }
}]

// Create topics
var topics = [
  'policy-events'
  'claim-events'
  'workflow-events'
]

resource topic 'Microsoft.ServiceBus/namespaces/topics@2022-10-01-preview' = [for topicName in topics: {
  parent: serviceBusNamespace
  name: topicName
  properties: {
    maxSizeInMegabytes: 1024
    requiresDuplicateDetection: false
  }
}]

output namespaceName string = serviceBusNamespace.name
output namespaceId string = serviceBusNamespace.id
output serviceBusEndpoint string = serviceBusNamespace.properties.serviceBusEndpoint
