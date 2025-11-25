# ================================================================
# Frontier Insurance - Smart Incremental Update Script
# ================================================================
# This script intelligently updates only changed components
# and maintains RBAC permissions across deployments
# ================================================================

param(
    [Parameter(Mandatory=$false)]
    [ValidateSet('dev', 'staging', 'prod')]
    [string]$Environment = 'dev',
    
    [Parameter(Mandatory=$false)]
    [ValidateSet('all', 'portal', 'functions', 'infrastructure', 'config')]
    [string[]]$Components = @('all'),
    
    [Parameter(Mandatory=$false)]
    [switch]$SkipRBAC,
    
    [Parameter(Mandatory=$false)]
    [switch]$Force
)

$ErrorActionPreference = 'Stop'

# ================================================================
# Helper Functions
# ================================================================

function Write-Log {
    param([string]$Message, [string]$Level = 'Info')
    $color = @{ Info = 'Cyan'; Success = 'Green'; Warning = 'Yellow'; Error = 'Red' }[$Level]
    Write-Host "[$Level] " -ForegroundColor $color -NoNewline
    Write-Host $Message
}

function Get-ComponentHash {
    param([string]$Path)
    
    if (!(Test-Path $Path)) { return $null }
    
    $files = Get-ChildItem -Path $Path -Recurse -File | 
        Where-Object { $_.Extension -in @('.py', '.ts', '.tsx', '.bicep', '.json') }
    
    $hash = ($files | 
        ForEach-Object { Get-FileHash $_.FullName -Algorithm MD5 } | 
        Select-Object -ExpandProperty Hash | 
        Sort-Object) -join ''
    
    return (Get-FileHash -InputStream ([System.IO.MemoryStream]::new([System.Text.Encoding]::UTF8.GetBytes($hash))) -Algorithm MD5).Hash
}

function Test-ComponentChanged {
    param(
        [string]$ComponentName,
        [string]$Path
    )
    
    $cacheFile = "$PSScriptRoot\..\customer-portal\.deploy-cache.json"
    $currentHash = Get-ComponentHash -Path $Path
    
    if (!(Test-Path $cacheFile)) {
        return $true
    }
    
    $cache = Get-Content $cacheFile | ConvertFrom-Json
    $previousHash = $cache.$ComponentName
    
    if ($Force) {
        Write-Log "Forcing update of $ComponentName (--Force)" -Level Warning
        return $true
    }
    
    if ($previousHash -ne $currentHash) {
        Write-Log "$ComponentName has changed (hash: $($currentHash.Substring(0,8)))" -Level Info
        return $true
    }
    
    Write-Log "$ComponentName unchanged - skipping" -Level Info
    return $false
}

function Save-ComponentHash {
    param(
        [string]$ComponentName,
        [string]$Path
    )
    
    $cacheFile = "$PSScriptRoot\..\customer-portal\.deploy-cache.json"
    $hash = Get-ComponentHash -Path $Path
    
    $cache = if (Test-Path $cacheFile) {
        Get-Content $cacheFile | ConvertFrom-Json -AsHashtable
    } else {
        @{}
    }
    
    $cache[$ComponentName] = $hash
    $cache['LastUpdate'] = Get-Date -Format 'o'
    $cache['Environment'] = $Environment
    
    $cache | ConvertTo-Json | Set-Content $cacheFile -Force
}

function Get-ResourceGroup {
    $rg = az group list --query "[?tags.Project=='Frontier Insurance' && tags.Environment=='$Environment'] | [0]" | ConvertFrom-Json
    if ($rg) {
        return $rg.name
    }
    return $null
}

function Ensure-RBACPermissions {
    param([string]$ResourceGroup)
    
    if ($SkipRBAC) {
        Write-Log "Skipping RBAC configuration (--SkipRBAC)" -Level Warning
        return
    }
    
    Write-Log "Ensuring RBAC permissions are configured..." -Level Info
    
    # Get current user identity
    $currentUser = az ad signed-in-user show | ConvertFrom-Json
    $userId = $currentUser.id
    
    # Get Function App identity
    $functionApp = az functionapp list --resource-group $ResourceGroup --query "[0]" | ConvertFrom-Json
    if ($functionApp) {
        $functionAppIdentity = az functionapp identity show `
            --name $functionApp.name `
            --resource-group $ResourceGroup | ConvertFrom-Json
        
        # Grant Cosmos DB access to Function App
        $cosmosAccount = az cosmosdb list --resource-group $ResourceGroup --query "[0]" | ConvertFrom-Json
        if ($cosmosAccount) {
            Write-Log "Granting Cosmos DB access to Function App..." -Level Info
            
            # Check if role assignment exists
            $existingRole = az cosmosdb sql role assignment list `
                --account-name $cosmosAccount.name `
                --resource-group $ResourceGroup `
                --query "[?principalId=='$($functionAppIdentity.principalId)'] | [0]" | ConvertFrom-Json
            
            if (!$existingRole) {
                $roleDefinitionId = az cosmosdb sql role definition list `
                    --account-name $cosmosAccount.name `
                    --resource-group $ResourceGroup `
                    --query "[?roleName=='Cosmos DB Built-in Data Contributor'].id | [0]" -o tsv
                
                if ($roleDefinitionId) {
                    az cosmosdb sql role assignment create `
                        --account-name $cosmosAccount.name `
                        --resource-group $ResourceGroup `
                        --role-definition-id $roleDefinitionId `
                        --principal-id $functionAppIdentity.principalId `
                        --scope "/"
                    
                    Write-Log "RBAC configured for Function App" -Level Success
                } else {
                    Write-Log "Could not find Cosmos DB role definition" -Level Warning
                }
            } else {
                Write-Log "RBAC already configured for Function App" -Level Info
            }
        }
    }
}

function Update-Portal {
    Write-Log "Updating customer portal..." -Level Info
    
    $portalPath = "$PSScriptRoot\..\customer-portal"
    
    if (Test-ComponentChanged -ComponentName 'portal' -Path $portalPath) {
        & "$PSScriptRoot\deploy-portal.ps1" -Environment $Environment -IncrementalOnly
        Save-ComponentHash -ComponentName 'portal' -Path $portalPath
    }
}

function Update-Functions {
    Write-Log "Updating Azure Functions..." -Level Info
    
    $functionsPath = "$PSScriptRoot\functions"
    
    if (Test-ComponentChanged -ComponentName 'functions' -Path $functionsPath) {
        $resourceGroup = Get-ResourceGroup
        $functionApp = az functionapp list --resource-group $resourceGroup --query "[0].name" -o tsv
        
        if ($functionApp) {
            Write-Log "Deploying functions to: $functionApp" -Level Info
            
            # Deploy claims function
            Push-Location "$functionsPath\claims"
            func azure functionapp publish $functionApp --python
            Pop-Location
            
            # Deploy new-business function  
            Push-Location "$functionsPath\new-business"
            func azure functionapp publish $functionApp --python
            Pop-Location
            
            Save-ComponentHash -ComponentName 'functions' -Path $functionsPath
            Write-Log "Functions updated successfully" -Level Success
        }
    }
}

function Update-Configuration {
    Write-Log "Updating configuration..." -Level Info
    
    $resourceGroup = Get-ResourceGroup
    if (!$resourceGroup) {
        Write-Log "Resource group not found for environment: $Environment" -Level Error
        return
    }
    
    # Get latest outputs
    $deploymentConfig = & "$PSScriptRoot\deploy-portal.ps1" -Environment $Environment -SkipBuild -IncrementalOnly
    
    Write-Log "Configuration updated" -Level Success
}

# ================================================================
# Main Flow
# ================================================================

function Main {
    Write-Host ""
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host "  Frontier Insurance - Smart Incremental Update" -ForegroundColor Cyan
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host ""
    
    # Get resource group
    $resourceGroup = Get-ResourceGroup
    if (!$resourceGroup) {
        Write-Log "No deployment found for environment: $Environment" -Level Error
        Write-Log "Run full deployment first: .\infrastructure\deploy.sh $Environment" -Level Info
        exit 1
    }
    
    Write-Log "Resource Group: $resourceGroup" -Level Info
    Write-Log "Environment: $Environment" -Level Info
    Write-Log "Components: $($Components -join ', ')" -Level Info
    Write-Host ""
    
    # Ensure RBAC permissions
    Ensure-RBACPermissions -ResourceGroup $resourceGroup
    
    # Update components
    $updated = @()
    
    if ($Components -contains 'all' -or $Components -contains 'portal') {
        Update-Portal
        $updated += 'portal'
    }
    
    if ($Components -contains 'all' -or $Components -contains 'functions') {
        Update-Functions
        $updated += 'functions'
    }
    
    if ($Components -contains 'all' -or $Components -contains 'config') {
        Update-Configuration
        $updated += 'config'
    }
    
    # Summary
    Write-Host ""
    Write-Host "================================================================" -ForegroundColor Green
    Write-Host "  UPDATE COMPLETE!" -ForegroundColor Green
    Write-Host "================================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Updated Components: " -NoNewline
    Write-Host ($updated -join ', ') -ForegroundColor Cyan
    Write-Host "Environment: " -NoNewline
    Write-Host $Environment -ForegroundColor Cyan
    Write-Host "Resource Group: " -NoNewline
    Write-Host $resourceGroup -ForegroundColor Cyan
    Write-Host ""
}

try {
    Main
}
catch {
    Write-Log "Update failed: $($_.Exception.Message)" -Level Error
    exit 1
}
