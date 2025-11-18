#!/bin/bash
# Grant Cosmos DB access to Container App using Cosmos DB RBAC

set -e

# Prevent Git Bash from converting paths
export MSYS_NO_PATHCONV=1

RESOURCE_GROUP="frontier-insurance-dev-rg"
CONTAINER_APP="frontier-app-dev"
COSMOS_ACCOUNT="frontier-cosmos-77j3dadp2kpai"

echo "Getting Container App managed identity..."
PRINCIPAL_ID=$(az containerapp show \
    --name "$CONTAINER_APP" \
    --resource-group "$RESOURCE_GROUP" \
    --query identity.principalId -o tsv)

echo "Principal ID: $PRINCIPAL_ID"

# Delete any existing role assignments first
echo "Checking for existing role assignments..."
EXISTING_ASSIGNMENTS=$(az cosmosdb sql role assignment list \
    --account-name "$COSMOS_ACCOUNT" \
    --resource-group "$RESOURCE_GROUP" \
    --query "[?principalId=='$PRINCIPAL_ID'].id" -o tsv)

if [ -n "$EXISTING_ASSIGNMENTS" ]; then
    echo "Deleting existing role assignments..."
    for assignment in $EXISTING_ASSIGNMENTS; do
        ASSIGNMENT_NAME=$(basename "$assignment")
        az cosmosdb sql role assignment delete \
            --account-name "$COSMOS_ACCOUNT" \
            --resource-group "$RESOURCE_GROUP" \
            --role-assignment-id "$ASSIGNMENT_NAME" \
            --yes
        echo "Deleted assignment: $ASSIGNMENT_NAME"
    done
fi

echo "Granting Cosmos DB Data Contributor role..."

# Use the built-in role definition ID (this is a well-known GUID)
# 00000000-0000-0000-0000-000000000002 = Cosmos DB Built-in Data Contributor
ROLE_DEF_ID="00000000-0000-0000-0000-000000000002"

echo "Using built-in role definition: $ROLE_DEF_ID"

# Create role assignment with scope = "/" and just the GUID
az cosmosdb sql role assignment create \
    --account-name "$COSMOS_ACCOUNT" \
    --resource-group "$RESOURCE_GROUP" \
    --scope "/" \
    --principal-id "$PRINCIPAL_ID" \
    --role-definition-id "$ROLE_DEF_ID"

echo "✅ Cosmos DB access granted!"
