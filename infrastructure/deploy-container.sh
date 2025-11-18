#!/bin/bash
# ================================================================
# Frontier Insurance - Container Build & Deploy Script
# ================================================================
# This script builds and deploys the containerized application
# to Azure Container Apps
# ================================================================

set -e

# ================================================================
# Configuration
# ================================================================

ENVIRONMENT=${1:-dev}
RESOURCE_PREFIX=${2:-frontier}
LOCATION=${3:-westus2}

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# ================================================================
# Functions
# ================================================================

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# ================================================================
# Main Script
# ================================================================

log_info "Building and deploying Frontier Insurance to Azure Container Apps"
log_info "Environment: $ENVIRONMENT"

# Get resource group and resource names
RESOURCE_GROUP="${RESOURCE_PREFIX}-insurance-${ENVIRONMENT}-rg"
CONTAINER_APP="${RESOURCE_PREFIX}-app-${ENVIRONMENT}"
ACR_NAME="${RESOURCE_PREFIX}acr$(date +%s | tail -c 5)"  # Unique ACR name
IMAGE_NAME="frontier-insurance"
IMAGE_TAG="$(date +%Y%m%d-%H%M%S)"

log_info "Resource Group: $RESOURCE_GROUP"
log_info "Container App: $CONTAINER_APP"
log_info "Image: $IMAGE_NAME:$IMAGE_TAG"

# ================================================================
# Step 1: Create Azure Container Registry (ACR)
# ================================================================

log_info "Creating Azure Container Registry..."

# Check if ACR exists
EXISTING_ACR=$(az acr list --resource-group "$RESOURCE_GROUP" --query "[0].name" -o tsv 2>/dev/null || echo "")

if [ -n "$EXISTING_ACR" ]; then
    ACR_NAME="$EXISTING_ACR"
    log_info "Using existing ACR: $ACR_NAME"
else
    az acr create \
        --resource-group "$RESOURCE_GROUP" \
        --name "$ACR_NAME" \
        --sku Basic \
        --admin-enabled true \
        --location "$LOCATION"
    
    log_info "Created ACR: $ACR_NAME"
fi

# Get ACR credentials
ACR_LOGIN_SERVER=$(az acr show --name "$ACR_NAME" --resource-group "$RESOURCE_GROUP" --query loginServer -o tsv)
ACR_USERNAME=$(az acr credential show --name "$ACR_NAME" --resource-group "$RESOURCE_GROUP" --query username -o tsv)
ACR_PASSWORD=$(az acr credential show --name "$ACR_NAME" --resource-group "$RESOURCE_GROUP" --query passwords[0].value -o tsv)

log_info "ACR Login Server: $ACR_LOGIN_SERVER"

# ================================================================
# Step 2: Build and Push Container Image (using ACR Build)
# ================================================================

log_info "Building container image in Azure (no local Docker required)..."

# Build image directly in ACR
FULL_IMAGE_NAME="$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
FULL_IMAGE_NAME_LATEST="$ACR_LOGIN_SERVER/$IMAGE_NAME:latest"

az acr build \
    --registry "$ACR_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --image "$IMAGE_NAME:$IMAGE_TAG" \
    --image "$IMAGE_NAME:latest" \
    --file Dockerfile \
    .

if [ $? -ne 0 ]; then
    log_error "ACR build failed"
    exit 1
fi

log_info "Image built and pushed successfully to ACR"

# ================================================================
# Step 3: Update Infrastructure with Container Image
# ================================================================

log_info "Deploying updated infrastructure..."

DEPLOYMENT_NAME="frontier-insurance-${ENVIRONMENT}-$(date +%Y%m%d-%H%M%S)"

az deployment sub create \
    --name "$DEPLOYMENT_NAME" \
    --location "$LOCATION" \
    --template-file infrastructure/bicep/main.bicep \
    --parameters \
        environment="$ENVIRONMENT" \
        location="$LOCATION" \
        resourcePrefix="$RESOURCE_PREFIX" \
        enableCosmosDB=true \
        enableAzureSQL=false \
        enableApplicationInsights=true \
        enableContainerApps=true \
        containerImage="$FULL_IMAGE_NAME" \
        containerRegistry="$ACR_LOGIN_SERVER" \
        containerRegistryUsername="$ACR_USERNAME" \
        containerRegistryPassword="$ACR_PASSWORD"

if [ $? -eq 0 ]; then
    log_info "Deployment completed successfully!"
else
    log_error "Deployment failed!"
    exit 1
fi

# ================================================================
# Step 4: Configure Container App with ACR credentials
# ================================================================

log_info "Configuring Container App with ACR credentials..."

# Update container app to use ACR
az containerapp registry set \
    --name "$CONTAINER_APP" \
    --resource-group "$RESOURCE_GROUP" \
    --server "$ACR_LOGIN_SERVER" \
    --username "$ACR_USERNAME" \
    --password "$ACR_PASSWORD"

# ================================================================
# Step 5: Grant Key Vault Access to Container App
# ================================================================

log_info "Granting Key Vault access to Container App..."

# Get subscription ID first (outside of any subcommand)
SUBSCRIPTION_ID=$(az account show --query id -o tsv)

# Get container app managed identity
CONTAINER_APP_IDENTITY=$(az containerapp show \
    --name "$CONTAINER_APP" \
    --resource-group "$RESOURCE_GROUP" \
    --query identity.principalId -o tsv)

if [ -n "$CONTAINER_APP_IDENTITY" ]; then
    # Get Key Vault name and resource ID
    KEY_VAULT_NAME=$(az keyvault list --resource-group "$RESOURCE_GROUP" --query "[0].name" -o tsv)
    
    if [ -n "$KEY_VAULT_NAME" ]; then
        log_info "Granting access to Key Vault: $KEY_VAULT_NAME"
        log_info "Using subscription: $SUBSCRIPTION_ID"
        
        # Build scope separately to avoid inline substitution issues
        KEYVAULT_SCOPE="/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.KeyVault/vaults/${KEY_VAULT_NAME}"
        
        # Create role assignment
        az role assignment create \
            --role "Key Vault Secrets User" \
            --assignee "$CONTAINER_APP_IDENTITY" \
            --scope "$KEYVAULT_SCOPE" || log_warn "Role assignment may already exist"
        
        log_info "Key Vault access granted"
    fi
fi

# ================================================================
# Step 6: Grant Cosmos DB Access to Container App
# ================================================================

log_info "Granting Cosmos DB access to Container App..."

# Get subscription ID first (outside of any subcommand)
SUBSCRIPTION_ID=$(az account show --query id -o tsv)

if [ -n "$CONTAINER_APP_IDENTITY" ]; then
    # Get Cosmos DB account name
    COSMOS_ACCOUNT_NAME=$(az cosmosdb list --resource-group "$RESOURCE_GROUP" --query "[0].name" -o tsv)
    
    if [ -n "$COSMOS_ACCOUNT_NAME" ]; then
        log_info "Granting access to Cosmos DB: $COSMOS_ACCOUNT_NAME"
        log_info "Using subscription: $SUBSCRIPTION_ID"
        
        # Build scope separately to avoid inline substitution issues
        COSMOS_SCOPE="/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.DocumentDB/databaseAccounts/${COSMOS_ACCOUNT_NAME}"
        
        # Grant Cosmos DB Data Contributor role
        az role assignment create \
            --role "Cosmos DB Built-in Data Contributor" \
            --assignee "$CONTAINER_APP_IDENTITY" \
            --scope "$COSMOS_SCOPE" || log_warn "Role assignment may already exist"
        
        log_info "Cosmos DB access granted"
        
        # Also set environment variables for Cosmos DB
        log_info "Setting Cosmos DB environment variables..."
        
        COSMOS_DB_NAME=$(az cosmosdb sql database list \
            --account-name "$COSMOS_ACCOUNT_NAME" \
            --resource-group "$RESOURCE_GROUP" \
            --query "[0].name" -o tsv)
        
        az containerapp update \
            --name "$CONTAINER_APP" \
            --resource-group "$RESOURCE_GROUP" \
            --set-env-vars \
                "COSMOS_ACCOUNT_NAME=$COSMOS_ACCOUNT_NAME" \
                "COSMOS_DATABASE_NAME=$COSMOS_DB_NAME"
        
        log_info "Cosmos DB environment variables set"
    fi
fi

# ================================================================
# Step 7: Get Container App URL
# ================================================================

CONTAINER_APP_URL=$(az containerapp show \
    --name "$CONTAINER_APP" \
    --resource-group "$RESOURCE_GROUP" \
    --query properties.configuration.ingress.fqdn -o tsv)

# ================================================================
# Summary
# ================================================================

log_info ""
log_info "==========================================="
log_info "DEPLOYMENT COMPLETE"
log_info "==========================================="
log_info "Container App URL: https://$CONTAINER_APP_URL"
log_info "API Documentation: https://$CONTAINER_APP_URL/api/docs"
log_info "Health Check: https://$CONTAINER_APP_URL/health"
log_info ""
log_info "Test the API:"
log_info "  curl https://$CONTAINER_APP_URL/health"
log_info ""
log_info "View logs:"
log_info "  az containerapp logs show --name $CONTAINER_APP --resource-group $RESOURCE_GROUP --follow"
log_info "==========================================="

# Save deployment info
cat > .env.container << EOF
# Container App Deployment Info
# Generated: $(date)

CONTAINER_APP_NAME=$CONTAINER_APP
CONTAINER_APP_URL=https://$CONTAINER_APP_URL
CONTAINER_REGISTRY=$ACR_LOGIN_SERVER
IMAGE_NAME=$FULL_IMAGE_NAME
RESOURCE_GROUP=$RESOURCE_GROUP
EOF

log_info "Deployment info saved to .env.container"
log_info "✅ Deployment complete!"
