# Private Networking for Frontier Insurance

## Overview

Private networking setup between Azure Container Apps and Cosmos DB eliminates daily firewall management.

**Architecture**: Container Apps → VNet (10.0.0.0/16) → Private Endpoint → Cosmos DB

**Cost**: Additional ~$10/month for Private Endpoint + DNS Zone

---

## Deployment

### New Deployment
```bash
az deployment sub create \
  --location westus2 \
  --template-file infrastructure/bicep/main.bicep \
  --parameters \
    environment=dev \
    resourcePrefix=frontier \
    enablePrivateNetworking=true
```

### Disable Private Networking (Testing Only)
```bash
az deployment sub create \
  --location westus2 \
  --template-file infrastructure/bicep/main.bicep \
  --parameters enablePrivateNetworking=false
```

---

## Configuration

### Bicep Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `enablePrivateNetworking` | `true` | Enable VNet and Private Endpoints |
| `publicNetworkAccess` | `Disabled` | Cosmos DB public access |

### VNet Configuration
- **VNet**: `10.0.0.0/16`
- **Container Apps Subnet**: `10.0.0.0/23` (minimum /23 required)
- **Private Endpoints Subnet**: `10.0.2.0/24`

---

## Verification

### Check Private Endpoint
```bash
az cosmosdb show \
  --name <cosmos-account> \
  --resource-group <rg> \
  --query "privateEndpointConnections[0].privateLinkServiceConnectionState.status"
```
Expected: `"Approved"`

### Verify DNS Resolution (from Container App)
```bash
az containerapp exec \
  --name <container-app> \
  --resource-group <rg> \
  --command "/bin/sh -c 'nslookup <cosmos-account>.documents.azure.com'"
```
Expected: Private IP `10.0.2.x` (NOT public IP)

---

## Troubleshooting

### Container App Can't Connect to Cosmos DB
1. Verify Private Endpoint status (see above)
2. Check Container Apps Environment has VNet integration:
   ```bash
   az containerapp env show --name <env> --resource-group <rg> \
     --query "properties.vnetConfiguration"
   ```

### Deployment Fails - "Subnet Too Small"
Container Apps requires minimum /23 subnet (512 IPs). Configured correctly by default.

### Public Access Still Works
```bash
az cosmosdb update \
  --name <cosmos-account> \
  --resource-group <rg> \
  --public-network-access Disabled
```

---

## Rollback

```bash
# Redeploy without private networking
az deployment sub create \
  --location westus2 \
  --template-file infrastructure/bicep/main.bicep \
  --parameters enablePrivateNetworking=false

# Re-enable public access
az cosmosdb update \
  --name <cosmos-account> \
  --resource-group <rg> \
  --public-network-access Enabled
```

---

## Resources

- [Azure Container Apps VNet Integration](https://learn.microsoft.com/azure/container-apps/vnet-custom)
- [Azure Private Link](https://learn.microsoft.com/azure/private-link/)
