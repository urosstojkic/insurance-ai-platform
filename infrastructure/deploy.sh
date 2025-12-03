#!/bin/bash
# ================================================================
# Frontier Insurance - Azure Infrastructure Deployment Script
# ================================================================
# This script deploys all Azure resources for the Frontier Insurance
# AI-Agent Native platform using Bicep templates.
# ================================================================

set -e

# ================================================================
# Configuration
# ================================================================

ENVIRONMENT=${1:-dev}
LOCATION=${2:-westus2}
RESOURCE_PREFIX=${3:-frontier}
SUBSCRIPTION_ID=${4:-}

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

check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check Azure CLI
    if ! command -v az &> /dev/null; then
        log_error "Azure CLI is not installed. Please install: https://docs.microsoft.com/cli/azure/install-azure-cli"
        exit 1
    fi
    
    # Check login status
    if ! az account show &> /dev/null; then
        log_error "Not logged in to Azure. Please run: az login"
        exit 1
    fi
    
    log_info "Prerequisites check passed!"
}

set_subscription() {
    if [ -n "$SUBSCRIPTION_ID" ]; then
        log_info "Setting subscription to: $SUBSCRIPTION_ID"
        az account set --subscription "$SUBSCRIPTION_ID"
    else
        CURRENT_SUB=$(az account show --query name -o tsv)
        log_warn "Using current subscription: $CURRENT_SUB"
        read -p "Continue with this subscription? (y/n) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            log_error "Deployment cancelled"
            exit 1
        fi
    fi
}

deploy_infrastructure() {
    log_info "Starting infrastructure deployment..."
    log_info "Environment: $ENVIRONMENT"
    log_info "Location: $LOCATION"
    log_info "Resource Prefix: $RESOURCE_PREFIX"
    
    # Prompt for private networking
    log_warn ""
    log_warn "Private Networking Configuration:"
    log_warn "  - Enables VNet integration for Container Apps"
    log_warn "  - Creates Private Endpoint for Cosmos DB"
    log_warn "  - Disables public access to Cosmos DB"
    log_warn "  - Additional cost: ~\$10/month"
    log_warn ""
    read -p "Enable private networking? (y/n) [y]: " -n 1 -r
    echo
    ENABLE_PRIVATE_NETWORKING=${REPLY:-y}
    
    if [[ $ENABLE_PRIVATE_NETWORKING =~ ^[Yy]$ ]]; then
        ENABLE_PRIVATE_NETWORKING_PARAM=true
        log_info "Private networking will be enabled"
    else
        ENABLE_PRIVATE_NETWORKING_PARAM=false
        log_warn "Private networking will be disabled (not recommended for production)"
    fi
    
    # Deploy main Bicep template
    DEPLOYMENT_NAME="frontier-insurance-${ENVIRONMENT}-$(date +%Y%m%d-%H%M%S)"
    
    log_info "Deployment name: $DEPLOYMENT_NAME"
    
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
            enablePrivateNetworking=$ENABLE_PRIVATE_NETWORKING_PARAM
    
    if [ $? -eq 0 ]; then
        log_info "Deployment completed successfully!"
    else
        log_error "Deployment failed!"
        exit 1
    fi
}

get_outputs() {
    log_info "Retrieving deployment outputs..."
    
    DEPLOYMENT_NAME=$(az deployment sub list --query "[?properties.provisioningState=='Succeeded'] | [0].name" -o tsv)
    
    if [ -z "$DEPLOYMENT_NAME" ]; then
        log_error "No successful deployments found"
        return 1
    fi
    
    log_info "Latest deployment: $DEPLOYMENT_NAME"
    
    # Get outputs
    RESOURCE_GROUP=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.resourceGroupName.value -o tsv)
    COSMOS_ENDPOINT=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.cosmosDBEndpoint.value -o tsv)
    STORAGE_ACCOUNT=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.storageAccountName.value -o tsv)
    KEY_VAULT_URI=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.keyVaultUri.value -o tsv)
    FUNCTION_APP=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.functionAppName.value -o tsv)
    APP_INSIGHTS_CONN=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.applicationInsightsConnectionString.value -o tsv)
    
    # Save to .env file
    ENV_FILE=".env.azure"
    log_info "Saving configuration to $ENV_FILE"
    
    cat > "$ENV_FILE" << EOF
# Azure Infrastructure Configuration
# Generated: $(date)
# Environment: $ENVIRONMENT

# Resource Group
AZURE_RESOURCE_GROUP=$RESOURCE_GROUP

# Cosmos DB
COSMOS_DB_ENDPOINT=$COSMOS_ENDPOINT
COSMOS_DB_DATABASE=frontier-insurance

# Storage Account
AZURE_STORAGE_ACCOUNT=$STORAGE_ACCOUNT

# Key Vault
AZURE_KEY_VAULT_URI=$KEY_VAULT_URI

# Azure Functions
AZURE_FUNCTION_APP=$FUNCTION_APP

# Application Insights
APPLICATIONINSIGHTS_CONNECTION_STRING=$APP_INSIGHTS_CONN

# Azure OpenAI (you need to fill these manually)
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-10-21
EOF
    
    log_info "Configuration saved to $ENV_FILE"
    log_info ""
    log_info "==========================================="
    log_info "DEPLOYMENT SUMMARY"
    log_info "==========================================="
    log_info "Resource Group: $RESOURCE_GROUP"
    log_info "Cosmos DB Endpoint: $COSMOS_ENDPOINT"
    log_info "Storage Account: $STORAGE_ACCOUNT"
    log_info "Key Vault: $KEY_VAULT_URI"
    log_info "Function App: $FUNCTION_APP"
    log_info "==========================================="
}

configure_secrets() {
    log_info "Configuring Key Vault secrets..."
    
    # Get Key Vault name from URI or directly from deployment
    if [ -n "$KEY_VAULT_URI" ]; then
        KEY_VAULT_NAME=$(echo "$KEY_VAULT_URI" | cut -d'/' -f3 | cut -d'.' -f1)
    fi
    
    # Fallback: get directly from resource group
    if [ -z "$KEY_VAULT_NAME" ] && [ -n "$RESOURCE_GROUP" ]; then
        KEY_VAULT_NAME=$(az keyvault list --resource-group "$RESOURCE_GROUP" --query "[0].name" -o tsv)
    fi
    
    if [ -z "$KEY_VAULT_NAME" ]; then
        log_error "Could not determine Key Vault name"
        log_warn "List Key Vaults in resource group:"
        if [ -n "$RESOURCE_GROUP" ]; then
            az keyvault list --resource-group "$RESOURCE_GROUP" --query "[].name" -o tsv
        fi
        return 1
    fi
    
    log_info "Key Vault Name: $KEY_VAULT_NAME"
    log_warn ""
    log_warn "Please set the following secrets in Key Vault manually:"
    log_warn "  az keyvault secret set --vault-name $KEY_VAULT_NAME --name 'AzureOpenAIKey' --value '<your-key>'"
    log_warn "  az keyvault secret set --vault-name $KEY_VAULT_NAME --name 'CosmosDBKey' --value '<cosmos-key>'"
    log_warn "  az keyvault secret set --vault-name $KEY_VAULT_NAME --name 'StorageAccountKey' --value '<storage-key>'"
}

# ================================================================
# Main Script
# ================================================================

main() {
    echo "================================================================"
    echo "  Frontier Insurance - Azure Deployment"
    echo "================================================================"
    echo ""
    
    check_prerequisites
    set_subscription
    deploy_infrastructure
    get_outputs
    configure_secrets
    
    echo ""
    log_info "✅ Deployment complete!"
    log_info "Next steps:"
    log_info "  1. Review $ENV_FILE and add your Azure OpenAI credentials"
    log_info "  2. Configure secrets in Key Vault"
    log_info "  3. Run: python infrastructure/scripts/initialize_database.py"
    log_info "  4. Test workflows: devui . --port 8080"
}

# Run main function
main
