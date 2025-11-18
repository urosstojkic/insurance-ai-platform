#!/bin/bash
# Grant Cosmos DB access to current Azure user

set -e

# Prevent Git Bash from converting paths
export MSYS_NO_PATHCONV=1

RESOURCE_GROUP="frontier-insurance-dev-rg"
COSMOS_ACCOUNT="frontier-cosmos-77j3dadp2kpai"

echo "Getting current user's principal ID..."
USER_PRINCIPAL_ID=$(az ad signed-in-user show --query id -o tsv)

echo "User Principal ID: $USER_PRINCIPAL_ID"

echo "Granting Cosmos DB Data Contributor role to current user..."

# Use the built-in role definition ID
# 00000000-0000-0000-0000-000000000002 = Cosmos DB Built-in Data Contributor
ROLE_DEF_ID="00000000-0000-0000-0000-000000000002"

# Create role assignment
az cosmosdb sql role assignment create \
    --account-name "$COSMOS_ACCOUNT" \
    --resource-group "$RESOURCE_GROUP" \
    --scope "/" \
    --principal-id "$USER_PRINCIPAL_ID" \
    --role-definition-id "$ROLE_DEF_ID"

echo "✅ Cosmos DB access granted to your user account!"
echo "You should now be able to view data in Azure Portal."
