#!/usr/bin/env bash
set -euo pipefail

# Disable MSYS path conversion for Git Bash
export MSYS_NO_PATHCONV=1

# Requires: Azure CLI installed and `az login` already completed.

confirm_yes() {
  local prompt="${1:-Continue?}"
  local reply
  read -r -p "$prompt [y/N]: " reply
  case "$reply" in
    [Yy]|[Yy][Ee][Ss]) return 0 ;;
    *) return 1 ;;
  esac
}

# ---- Inputs ----
read -rp "Enter the Azure Subscription ID: " subscriptionId
read -rp "Enter the Resource Group name: " resourceGroup
read -rp "Enter the Cosmos DB account name: " accountName

# ---- Pre-flight checks ----
if ! command -v az >/dev/null 2>&1; then
  echo "Azure CLI ('az') not found. Please install Azure CLI and try again." >&2
  exit 1
fi

if ! az account show >/dev/null 2>&1; then
  echo "You're not logged in. Run 'az login' and try again." >&2
  exit 1
fi

# ---- Set subscription ----
echo "Setting Azure subscription to $subscriptionId..."
az account set --subscription "$subscriptionId" || { echo "Failed to set the subscription. Check the Subscription ID and your access." >&2; exit 1; }

# ---- Constants & Scope ----
roleName="Custom-CosmosDB-Metadata-Analytics-Reader"
scope="/subscriptions/$subscriptionId/resourceGroups/$resourceGroup/providers/Microsoft.DocumentDB/databaseAccounts/$accountName"
jsonFile="Custom-CosmosDB-RBAC-for-Mirroring.json"
wroteJson="no"

# ---- Ensure role definition exists ----
echo "Checking for existing Cosmos DB SQL role definition '$roleName'..."
roleId=$(az cosmosdb sql role definition list \
  --account-name "$accountName" \
  --resource-group "$resourceGroup" \
  --query "[?roleName=='$roleName'].id | [0]" -o tsv 2>/dev/null || true)

if [ -z "${roleId:-}" ] || [ "$roleId" = "None" ] || [ "$roleId" = "null" ]; then
  if command -v uuidgen >/dev/null 2>&1; then
    roleId=$(uuidgen)
  else
    roleId=$(python -c "import uuid; print(uuid.uuid4())")
  fi

  echo "No existing role found. Creating new role definition with Id $roleId..."

  jsonBody=$(cat <<EOJSON
{
  "Id": "$roleId",
  "RoleName": "$roleName",
  "Type": "CustomRole",
  "AssignableScopes": [
    "$scope"
  ],
  "Permissions": [
    {
      "DataActions": [
        "Microsoft.DocumentDB/databaseAccounts/readMetadata",
        "Microsoft.DocumentDB/databaseAccounts/readAnalytics"
      ],
      "NotDataActions": []
    }
  ]
}
EOJSON
)

  printf '%s\n' "$jsonBody" > "$jsonFile"
  
  az cosmosdb sql role definition create \
    --account-name "$accountName" \
    --resource-group "$resourceGroup" \
    --body "@${jsonFile}"

  echo "Created role definition '$roleName' ($roleId)."
else
  echo "Found existing role definition '$roleName'."
  # Extract just the GUID from the full path
  roleGuid=$(echo "$roleId" | grep -oE '[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}' | tail -1)
  echo "Role GUID: $roleGuid"
fi

# ---- Assign to current signed-in user ----
echo "Retrieving signed-in user ObjectId..."
principalId=$(az ad signed-in-user show --query id -o tsv 2>/dev/null || true)
if [ -z "${principalId:-}" ]; then
  echo "Could not determine the signed-in user automatically."
  read -rp "Enter the principal id (objectId) to assign the role to: " principalId
fi

echo "Current principal: $principalId"

# Use just the GUID for role definition ID
if [ -z "${roleGuid:-}" ]; then
  roleGuid=$(echo "$roleId" | grep -oE '[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}' | tail -1)
fi

echo "Checking for existing role assignment..."
existingAssignmentId=$(az cosmosdb sql role assignment list \
    --account-name "$accountName" \
    --resource-group "$resourceGroup" \
    --query "[?principalId=='$principalId'] | [0].id" -o tsv 2>/dev/null || true)

if [ -n "${existingAssignmentId:-}" ] && [ "$existingAssignmentId" != "None" ]; then
  echo "Role assignment already exists."
else
  echo "Creating role assignment for principal $principalId..."
  
  # Use double slash for scope to prevent path conversion
  az cosmosdb sql role assignment create \
    --account-name "$accountName" \
    --resource-group "$resourceGroup" \
    --role-definition-id "$roleGuid" \
    --principal-id "$principalId" \
    --scope "//"
  
  echo "✅ Role assigned successfully."
fi

echo ""
echo "Summary"
echo "-------"
echo "Subscription : $subscriptionId"
echo "ResourceGroup: $resourceGroup"
echo "Account      : $accountName"
echo "Role Name    : $roleName"
echo "Role GUID    : $roleGuid"
echo "Principal Id : $principalId"
