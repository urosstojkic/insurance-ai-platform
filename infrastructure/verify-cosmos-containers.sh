#!/bin/bash
# Verify and create Cosmos DB containers if needed

set -e

# Prevent Git Bash from converting paths
export MSYS_NO_PATHCONV=1

RESOURCE_GROUP="frontier-insurance-dev-rg"
COSMOS_ACCOUNT="frontier-cosmos-77j3dadp2kpai"
DATABASE_NAME="frontier-insurance"

echo "Checking Cosmos DB setup..."
echo "Account: $COSMOS_ACCOUNT"
echo "Database: $DATABASE_NAME"
echo ""

# Check if database exists
echo "Checking if database exists..."
DB_EXISTS=$(az cosmosdb sql database exists \
    --account-name "$COSMOS_ACCOUNT" \
    --resource-group "$RESOURCE_GROUP" \
    --name "$DATABASE_NAME" -o tsv)

if [ "$DB_EXISTS" = "true" ]; then
    echo "✓ Database exists: $DATABASE_NAME"
else
    echo "✗ Database does not exist: $DATABASE_NAME"
    echo "Creating database..."
    az cosmosdb sql database create \
        --account-name "$COSMOS_ACCOUNT" \
        --resource-group "$RESOURCE_GROUP" \
        --name "$DATABASE_NAME"
    echo "✓ Database created"
fi

echo ""
echo "Checking containers..."

# List of containers with their partition keys
declare -A CONTAINERS
CONTAINERS=(
    ["customers"]="/customer_id"
    ["policies"]="/customer_id"
    ["claims"]="/policy_id"
    ["workflow_executions"]="/workflow_name"
    ["workflow_steps"]="/execution_id"
    ["events"]="/event_category"
    ["documents"]="/related_entity_type"
)

# Check each container
for container in "${!CONTAINERS[@]}"; do
    partition_key="${CONTAINERS[$container]}"
    
    echo "Checking container: $container (partition key: $partition_key)"
    
    # Try to get container
    CONTAINER_EXISTS=$(az cosmosdb sql container exists \
        --account-name "$COSMOS_ACCOUNT" \
        --resource-group "$RESOURCE_GROUP" \
        --database-name "$DATABASE_NAME" \
        --name "$container" -o tsv 2>/dev/null || echo "false")
    
    if [ "$CONTAINER_EXISTS" = "true" ]; then
        echo "  ✓ Container exists: $container"
    else
        echo "  ✗ Container does not exist: $container"
        echo "  Creating container..."
        
        az cosmosdb sql container create \
            --account-name "$COSMOS_ACCOUNT" \
            --resource-group "$RESOURCE_GROUP" \
            --database-name "$DATABASE_NAME" \
            --name "$container" \
            --partition-key-path "$partition_key" \
            --throughput 400
        
        echo "  ✓ Container created: $container"
    fi
done

echo ""
echo "======================================"
echo "✅ Cosmos DB setup verification complete!"
echo "======================================"
echo ""
echo "You can now run: python scripts/populate_cosmos_db.py"
