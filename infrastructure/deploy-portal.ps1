# ================================================================
# Frontier Insurance - Customer Portal Deployment Script
# ================================================================
# This PowerShell script deploys the customer portal to Azure
# with optimized incremental updates and automatic configuration
# ================================================================

param(
    [Parameter(Mandatory=$false)]
    [ValidateSet('dev', 'staging', 'prod')]
    [string]$Environment = 'dev',
    
    [Parameter(Mandatory=$false)]
    [string]$ResourceGroupName = '',
    
    [Parameter(Mandatory=$false)]
    [string]$Location = 'westus2',
    
    [Parameter(Mandatory=$false)]
    [switch]$SkipBuild,
    
    [Parameter(Mandatory=$false)]
    [switch]$IncrementalOnly,
    
    [Parameter(Mandatory=$false)]
    [switch]$SkipRBAC
)

# ================================================================
# Configuration
# ================================================================

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$script:Colors = @{
    Info = 'Cyan'
    Success = 'Green'
    Warning = 'Yellow'
    Error = 'Red'
}

# ================================================================
# Helper Functions
# ================================================================

function Write-Log {
    param(
        [string]$Message,
        [ValidateSet('Info', 'Success', 'Warning', 'Error')]
        [string]$Level = 'Info'
    )
    
    $timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    $color = $script:Colors[$Level]
    Write-Host "[$timestamp] " -NoNewline
    Write-Host "[$Level] " -ForegroundColor $color -NoNewline
    Write-Host $Message
}

function Test-Prerequisites {
    Write-Log "Checking prerequisites..." -Level Info
    
    # Check Azure CLI
    if (!(Get-Command az -ErrorAction SilentlyContinue)) {
        Write-Log "Azure CLI not found. Please install: https://aka.ms/installazurecliwindows" -Level Error
        exit 1
    }
    
    # Check Node.js
    if (!(Get-Command node -ErrorAction SilentlyContinue)) {
        Write-Log "Node.js not found. Please install: https://nodejs.org/" -Level Error
        exit 1
    }
    
    # Check if logged in
    $account = az account show 2>$null | ConvertFrom-Json
    if (!$account) {
        Write-Log "Not logged in to Azure. Running az login..." -Level Warning
        az login
    }
    
    Write-Log "Prerequisites check passed!" -Level Success
}

function Get-ExistingDeployment {
    Write-Log "Checking for existing deployment..." -Level Info
    
    # Find resource group
    if ([string]::IsNullOrEmpty($ResourceGroupName)) {
        $rg = az group list --query "[?tags.Project=='Frontier Insurance' && tags.Environment=='$Environment'] | [0]" | ConvertFrom-Json
        if ($rg) {
            $script:ResourceGroupName = $rg.name
            Write-Log "Found existing resource group: $($script:ResourceGroupName)" -Level Success
            return $true
        } else {
            Write-Log "No existing deployment found for environment: $Environment" -Level Warning
            return $false
        }
    } else {
        $script:ResourceGroupName = $ResourceGroupName
        $exists = az group exists --name $ResourceGroupName
        if ($exists -eq 'true') {
            Write-Log "Using resource group: $ResourceGroupName" -Level Info
            return $true
        }
        return $false
    }
}

function Get-DeploymentOutputs {
    param([string]$ResourceGroup)
    
    Write-Log "Retrieving deployment configuration..." -Level Info
    
    # Get Function App URL
    $functionApp = az functionapp list --resource-group $ResourceGroup --query "[0]" | ConvertFrom-Json
    if ($functionApp) {
        $functionAppUrl = "https://$($functionApp.defaultHostName)"
        Write-Log "Function App URL: $functionAppUrl" -Level Info
        return @{
            FunctionAppUrl = $functionAppUrl
            FunctionAppName = $functionApp.name
        }
    }
    
    return $null
}

function Build-Portal {
    Write-Log "Building customer portal..." -Level Info
    
    Push-Location -Path "$PSScriptRoot\..\customer-portal"
    
    try {
        # Install dependencies if needed
        if (!(Test-Path "node_modules")) {
            Write-Log "Installing dependencies..." -Level Info
            npm install
        }
        
        # Build for production
        Write-Log "Building production bundle..." -Level Info
        $env:VITE_API_MODE = 'azure'
        npm run build
        
        if ($LASTEXITCODE -ne 0) {
            throw "Build failed"
        }
        
        Write-Log "Build completed successfully!" -Level Success
    }
    finally {
        Pop-Location
    }
}

function Deploy-StaticWebApp {
    param(
        [string]$ResourceGroup,
        [string]$ApiUrl
    )
    
    Write-Log "Deploying Static Web App..." -Level Info
    
    $staticWebAppName = "frontier-portal-$Environment"
    
    # Check if Static Web App exists
    $existingApp = $null
    try {
        $existingApp = az staticwebapp show `
            --name $staticWebAppName `
            --resource-group $ResourceGroup `
            --query "id" `
            -o tsv 2>$null
    } catch {
        # App doesn't exist, will create it
        $existingApp = $null
    }
    
    if (!$existingApp) {
        Write-Log "Creating new Static Web App: $staticWebAppName" -Level Info
        
        # Deploy Bicep template for Static Web App
        $deployResult = az deployment group create `
            --resource-group $ResourceGroup `
            --template-file "$PSScriptRoot\bicep\modules\static-web-app.bicep" `
            --parameters `
                staticWebAppName=$staticWebAppName `
                location=$Location `
                skuName='Free' `
            2>&1
        
        if ($LASTEXITCODE -ne 0) {
            throw "Failed to create Static Web App: $deployResult"
        }
        
        Write-Log "Waiting for Static Web App to be ready..." -Level Info
        Start-Sleep -Seconds 10
        
        $existingApp = az staticwebapp show `
            --name $staticWebAppName `
            --resource-group $ResourceGroup | ConvertFrom-Json
        
        if (!$existingApp) {
            throw "Static Web App was not created successfully"
        }
    }
    
    # Get deployment token
    $deploymentToken = az staticwebapp secrets list `
        --name $staticWebAppName `
        --resource-group $ResourceGroup `
        --query "properties.apiKey" -o tsv
    
    # Upload built files using SWA CLI
    Write-Log "Uploading built files to Static Web App..." -Level Info
    
    # Install SWA CLI if not present
    if (!(Get-Command swa -ErrorAction SilentlyContinue)) {
        Write-Log "Installing Azure Static Web Apps CLI..." -Level Info
        npm install -g @azure/static-web-apps-cli
    }
    
    Push-Location -Path "$PSScriptRoot\..\customer-portal"
    try {
        swa deploy ./dist `
            --deployment-token $deploymentToken `
            --env production
        
        Write-Log "Deployment completed!" -Level Success
    }
    finally {
        Pop-Location
    }
    
    $portalUrl = "https://$($existingApp.properties.defaultHostname)"
    Write-Log "Portal URL: $portalUrl" -Level Success
    
    return $portalUrl
}

function Configure-Environment {
    param(
        [string]$ResourceGroupName
    )
    
    Write-Log "Configuring environment variables..." -Level Info
    
    # Query Azure for VNet-enabled Container App URL
    Write-Log "Querying Container App URL from Azure..." -Level Info
    
    try {
        $containerApp = az containerapp show `
            --name "frontier-app-dev-vnet" `
            --resource-group $ResourceGroupName `
            --query "{fqdn:properties.configuration.ingress.fqdn}" `
            -o json | ConvertFrom-Json
        
        if (-not $containerApp.fqdn) {
            throw "Could not retrieve Container App FQDN"
        }
        
        $ContainerAppUrl = "https://$($containerApp.fqdn)"
        Write-Log "Using Container App: $ContainerAppUrl" -Level Success
    }
    catch {
        Write-Log "Failed to query Container App, falling back to hardcoded URL" -Level Warning
        $ContainerAppUrl = "https://frontier-app-dev-vnet.orangecoast-0b27717a.westus2.azurecontainerapps.io"
    }
    
    $envFile = "$PSScriptRoot\..\customer-portal\.env.production"
    
    $envContent = @"
# Azure Production Configuration
# Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
# API Backend: VNet-enabled Container App with private endpoint to Cosmos DB

VITE_API_MODE=azure
VITE_AZURE_API_URL=$ContainerAppUrl
"@
    
    Set-Content -Path $envFile -Value $envContent -Force
    Write-Log "Environment configuration saved to .env.production" -Level Success
}

function Configure-CORS {
    param(
        [string]$FunctionAppName,
        [string]$PortalUrl
    )
    
    if ($SkipRBAC) {
        Write-Log "Skipping CORS configuration (--SkipRBAC)" -Level Warning
        return
    }
    
    Write-Log "Configuring CORS for Function App..." -Level Info
    
    # Add portal URL to CORS allowed origins
    az functionapp cors add `
        --name $FunctionAppName `
        --resource-group $script:ResourceGroupName `
        --allowed-origins $PortalUrl
    
    Write-Log "CORS configured successfully" -Level Success
}

function Test-Deployment {
    param([string]$PortalUrl)
    
    Write-Log "Testing deployment..." -Level Info
    
    try {
        $response = Invoke-WebRequest -Uri $PortalUrl -Method Get -UseBasicParsing -TimeoutSec 10
        if ($response.StatusCode -eq 200) {
            Write-Log "Portal is accessible and responding!" -Level Success
            return $true
        }
    }
    catch {
        Write-Log "Portal test failed: $($_.Exception.Message)" -Level Warning
        Write-Log "The portal may take a few minutes to become available" -Level Info
        return $false
    }
}

function Save-DeploymentInfo {
    param(
        [string]$PortalUrl,
        [string]$FunctionAppUrl
    )
    
    $deploymentInfo = @{
        Timestamp = Get-Date -Format 'o'
        Environment = $Environment
        ResourceGroup = $script:ResourceGroupName
        PortalUrl = $PortalUrl
        FunctionAppUrl = $FunctionAppUrl
    }
    
    $infoFile = "$PSScriptRoot\..\customer-portal\.deployment-info.json"
    $deploymentInfo | ConvertTo-Json | Set-Content -Path $infoFile -Force
    
    Write-Log "Deployment info saved to .deployment-info.json" -Level Success
}

# ================================================================
# Main Deployment Flow
# ================================================================

function Main {
    Write-Host ""
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host "  Frontier Insurance - Customer Portal Deployment" -ForegroundColor Cyan
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host ""
    
    # Step 1: Prerequisites
    Test-Prerequisites
    
    # Step 2: Check existing deployment
    $hasExisting = Get-ExistingDeployment
    
    if (!$hasExisting -and $IncrementalOnly) {
        Write-Log "No existing deployment found. Cannot perform incremental update." -Level Error
        Write-Log "Run without --IncrementalOnly to create initial deployment" -Level Info
        exit 1
    }
    
    # Step 3: Get deployment configuration
    $deploymentConfig = Get-DeploymentOutputs -ResourceGroup $script:ResourceGroupName
    
    if (!$deploymentConfig) {
        Write-Log "Could not retrieve deployment configuration" -Level Error
        Write-Log "Make sure the backend infrastructure is deployed first" -Level Warning
        Write-Log "Run: .\infrastructure\deploy.sh $Environment" -Level Info
        exit 1
    }
    
    # Step 4: Configure environment
    Configure-Environment -ResourceGroupName $script:ResourceGroupName
    
    # Step 5: Build portal (unless skipped)
    if (!$SkipBuild) {
        Build-Portal
    } else {
        Write-Log "Skipping build (--SkipBuild)" -Level Warning
    }
    
    # Step 6: Deploy Static Web App
    $portalUrl = Deploy-StaticWebApp `
        -ResourceGroup $script:ResourceGroupName `
        -ApiUrl $deploymentConfig.FunctionAppUrl
    
    # Step 7: Configure CORS
    Configure-CORS `
        -FunctionAppName $deploymentConfig.FunctionAppName `
        -PortalUrl $portalUrl
    
    # Step 8: Test deployment
    Test-Deployment -PortalUrl $portalUrl
    
    # Step 9: Save deployment info
    Save-DeploymentInfo `
        -PortalUrl $portalUrl `
        -FunctionAppUrl $deploymentConfig.FunctionAppUrl
    
    # Summary
    Write-Host ""
    Write-Host "================================================================" -ForegroundColor Green
    Write-Host "  DEPLOYMENT COMPLETE!" -ForegroundColor Green
    Write-Host "================================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Portal URL:       " -NoNewline
    Write-Host $portalUrl -ForegroundColor Cyan
    Write-Host "API Endpoint:     " -NoNewline
    Write-Host $deploymentConfig.FunctionAppUrl -ForegroundColor Cyan
    Write-Host "Resource Group:   " -NoNewline
    Write-Host $script:ResourceGroupName -ForegroundColor Cyan
    Write-Host "Environment:      " -NoNewline
    Write-Host $Environment -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Next Steps:" -ForegroundColor Yellow
    Write-Host "  1. Visit the portal: $portalUrl"
    Write-Host "  2. Test the quote flow"
    Write-Host "  3. Monitor Application Insights for telemetry"
    Write-Host ""
}

# Run main function
try {
    Main
}
catch {
    Write-Log "Deployment failed: $($_.Exception.Message)" -Level Error
    Write-Log "Stack trace: $($_.ScriptStackTrace)" -Level Error
    exit 1
}
