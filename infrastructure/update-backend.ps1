# ================================================================
# Update Backend Container App Only
# ================================================================
# This script rebuilds and redeploys only the backend Container App
# without affecting other infrastructure components
# ================================================================

param(
    [string]$ResourceGroup = "frontier-insurance-dev-rg",
    [string]$ContainerAppName = "frontier-app-dev-vnet",
    [string]$AcrName = "frontieracr5117",
    [string]$ImageName = "frontier-app-dev-vnet"
)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Backend Container Update Script" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan

# Check prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

if (-not (Get-Command az -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Azure CLI is not installed" -ForegroundColor Red
    exit 1
}

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "WARNING: Docker is not installed. Will use ACR build instead." -ForegroundColor Yellow
    $useAcrBuild = $true
} else {
    $useAcrBuild = $false
}

# Verify logged in to Azure
try {
    $account = az account show 2>$null | ConvertFrom-Json
    Write-Host " Logged in as: $($account.user.name)" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Not logged in to Azure. Run 'az login' first." -ForegroundColor Red
    exit 1
}

# Generate timestamp tag
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$imageTag = $timestamp

Write-Host "`nConfiguration:" -ForegroundColor Cyan
Write-Host "  Resource Group: $ResourceGroup"
Write-Host "  Container App: $ContainerAppName"
Write-Host "  ACR: $AcrName"
Write-Host "  Image: ${ImageName}:${imageTag}"
Write-Host ""

# Confirm before proceeding
$confirmation = Read-Host "Continue with backend update? (Y/N)"
if ($confirmation -ne 'Y' -and $confirmation -ne 'y') {
    Write-Host "Update cancelled." -ForegroundColor Yellow
    exit 0
}

try {
    # Get the project root directory (parent of infrastructure folder)
    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
    $projectRoot = Split-Path -Parent $scriptDir
    
    # Step 1: Build and push new container image
    Write-Host "`n[1/3] Building container image..." -ForegroundColor Cyan
    Write-Host "Project root: $projectRoot" -ForegroundColor Gray
    
    if ($useAcrBuild) {
        Write-Host "Using Azure Container Registry build (cloud-based)..." -ForegroundColor Yellow
        
        az acr build `
            --registry $AcrName `
            --image "${ImageName}:${imageTag}" `
            --image "${ImageName}:latest" `
            $projectRoot
            
        if ($LASTEXITCODE -ne 0) {
            throw "ACR build failed"
        }
    } else {
        Write-Host "Building image locally with Docker..." -ForegroundColor Yellow
        
        # Login to ACR
        az acr login --name $AcrName
        if ($LASTEXITCODE -ne 0) {
            throw "ACR login failed"
        }
        
        # Build image from project root
        Push-Location $projectRoot
        try {
            docker build -t "${AcrName}.azurecr.io/${ImageName}:${imageTag}" `
                         -t "${AcrName}.azurecr.io/${ImageName}:latest" `
                         -f Dockerfile .
            
            if ($LASTEXITCODE -ne 0) {
                throw "Docker build failed"
            }
            
            # Push to ACR
            Write-Host "Pushing image to ACR..." -ForegroundColor Yellow
            docker push "${AcrName}.azurecr.io/${ImageName}:${imageTag}"
            docker push "${AcrName}.azurecr.io/${ImageName}:latest"
            
            if ($LASTEXITCODE -ne 0) {
                throw "Docker push failed"
            }
        } finally {
            Pop-Location
        }
    }
    
    Write-Host " Container image built successfully!" -ForegroundColor Green
    
    # Step 2: Configure ACR credentials if needed
    Write-Host "`n[2/3] Configuring Container App registry access..." -ForegroundColor Cyan
    
    # Enable admin access on ACR
    az acr update --name $AcrName --admin-enabled true --output none
    
    # Get ACR credentials
    $acrPassword = az acr credential show --name $AcrName --query "passwords[0].value" -o tsv
    
    # Configure Container App registry
    az containerapp registry set `
        --name $ContainerAppName `
        --resource-group $ResourceGroup `
        --server "${AcrName}.azurecr.io" `
        --username $AcrName `
        --password $acrPassword `
        --output none
    
    Write-Host " Registry configured successfully!" -ForegroundColor Green
    
    # Step 3: Update Container App with new image
    Write-Host "`n[3/3] Updating Container App..." -ForegroundColor Cyan
    Write-Host "This may take 2-3 minutes..." -ForegroundColor Yellow
    
    az containerapp update `
        --name $ContainerAppName `
        --resource-group $ResourceGroup `
        --image "${AcrName}.azurecr.io/${ImageName}:latest" `
        --output none
    
    if ($LASTEXITCODE -ne 0) {
        throw "Container App update failed"
    }
    
    Write-Host " Container App updated successfully!" -ForegroundColor Green
    
    # Step 4: Configure AI Foundry Permissions
    Write-Host "`n[4/4] Configuring AI Foundry permissions..." -ForegroundColor Cyan
    
    try {
        # Get the Container App's managed identity principal ID
        $principalId = az containerapp show `
            --name $ContainerAppName `
            --resource-group $ResourceGroup `
            --query "identity.principalId" -o tsv
        
        if ($principalId) {
            # Get AI Foundry project resource ID (adjust the name if different)
            $aiProjectId = az resource list `
                --resource-group $ResourceGroup `
                --resource-type "Microsoft.MachineLearningServices/workspaces" `
                --query "[0].id" -o tsv
            
            if ($aiProjectId) {
                # Assign Azure AI Developer role to the Container App's managed identity
                Write-Host "  Granting Azure AI Developer role to Container App..." -ForegroundColor Yellow
                az role assignment create `
                    --assignee $principalId `
                    --role "Azure AI Developer" `
                    --scope $aiProjectId `
                    --output none 2>$null
                
                Write-Host " AI Foundry permissions configured!" -ForegroundColor Green
            } else {
                Write-Host " Warning: AI Foundry project not found in resource group" -ForegroundColor Yellow
            }
        }
    } catch {
        Write-Host " Warning: Could not configure AI Foundry permissions automatically" -ForegroundColor Yellow
        Write-Host "  You may need to grant permissions manually in Azure Portal" -ForegroundColor White
    }
    
    # Get Container App URL
    Write-Host "`nRetrieving Container App URL..." -ForegroundColor Cyan
    $appUrl = az containerapp show `
        --name $ContainerAppName `
        --resource-group $ResourceGroup `
        --query "properties.configuration.ingress.fqdn" -o tsv
    
    if ($appUrl) {
        $fullUrl = "https://$appUrl"
        Write-Host " Container App URL: $fullUrl" -ForegroundColor Green
    }
    
    # Summary
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "DEPLOYMENT SUCCESSFUL!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "`nDeployment Details:" -ForegroundColor White
    Write-Host "  Image: ${AcrName}.azurecr.io/${ImageName}:${imageTag}" -ForegroundColor White
    Write-Host "  Tag: latest" -ForegroundColor White
    if ($appUrl) {
        Write-Host "  API URL: $fullUrl" -ForegroundColor White
    }
    Write-Host "`nNext Steps:" -ForegroundColor Yellow
    Write-Host "  1. Wait 1-2 minutes for the new revision to become active" -ForegroundColor White
    Write-Host "  2. Test the API health endpoint: ${fullUrl}/health" -ForegroundColor White
    Write-Host "  3. Test customer registration: ${fullUrl}/api/customers/register" -ForegroundColor White
    Write-Host "`n========================================`n" -ForegroundColor Cyan
    
} catch {
    Write-Host "`n========================================" -ForegroundColor Red
    Write-Host "DEPLOYMENT FAILED!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
    Write-Host "`nPlease check the error message above and try again.`n" -ForegroundColor Yellow
    exit 1
}
