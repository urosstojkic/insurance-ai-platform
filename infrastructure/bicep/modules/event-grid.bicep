// Azure Event Grid Bicep Module
param topicName string
param location string

resource eventGridTopic 'Microsoft.EventGrid/topics@2023-06-01-preview' = {
  name: topicName
  location: location
  properties: {
    inputSchema: 'CloudEventSchemaV1_0'
    publicNetworkAccess: 'Enabled'
  }
}

output topicName string = eventGridTopic.name
output topicId string = eventGridTopic.id
output topicEndpoint string = eventGridTopic.properties.endpoint
