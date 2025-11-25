# Stage Essential Files for Commit
# Run this script to stage only the production-ready files

Write-Host "Staging production-ready files for commit..." -ForegroundColor Cyan
Write-Host ""

# Backend
Write-Host "Backend (2 files)..." -ForegroundColor Yellow
git add src/api/app.py
git add src/api/cosmos_client.py

# Frontend - Core
Write-Host "Frontend - Core Components (13 files)..." -ForegroundColor Yellow
git add customer-portal/src/components/AgentOutput.tsx
git add customer-portal/src/components/DashboardSkeleton.tsx
git add customer-portal/src/components/EmptyState.tsx

# Frontend - Pages
git add customer-portal/src/pages/Dashboard.tsx
git add customer-portal/src/pages/FileClaimPage.tsx
git add customer-portal/src/pages/InsuranceApplication.tsx
git add customer-portal/src/pages/QuoteResultPage.tsx
git add customer-portal/src/pages/ClaimResultPage.tsx
git add customer-portal/src/pages/RegisterPage.tsx

# Frontend - Services & Config
git add customer-portal/src/services/api.service.ts
git add customer-portal/src/types/api.types.ts
git add customer-portal/src/config/api.config.ts
git add customer-portal/src/mocks/handlers.ts
git add customer-portal/src/App.tsx

# Frontend - Config Files
Write-Host "Frontend - Configuration (3 files)..." -ForegroundColor Yellow
git add customer-portal/vite.config.ts
git add customer-portal/public/staticwebapp.config.json
git add customer-portal/.env.production.template

# Infrastructure
Write-Host "Infrastructure (2 files)..." -ForegroundColor Yellow
git add infrastructure/bicep/main.bicep
git add infrastructure/bicep/modules/static-web-app.bicep

# Documentation & Config
Write-Host "Documentation & Config (3 files)..." -ForegroundColor Yellow
git add .gitignore
git add CHANGELOG.md
git add TEST_LOCAL.md
git add customer-portal/DEPLOYMENT_GUIDE.md

# Optional: Deployment Scripts (large but useful)
Write-Host ""
Write-Host "Do you want to include deployment scripts? (Y/N)" -ForegroundColor Yellow
Write-Host "  - infrastructure/update-backend.ps1" -ForegroundColor Gray
Write-Host "  - infrastructure/deploy-portal.ps1" -ForegroundColor Gray
Write-Host "  - infrastructure/update-deployment.ps1" -ForegroundColor Gray
$include = Read-Host

if ($include -eq 'Y' -or $include -eq 'y') {
    Write-Host "Including deployment scripts..." -ForegroundColor Green
    git add infrastructure/update-backend.ps1
    git add infrastructure/deploy-portal.ps1
    git add infrastructure/update-deployment.ps1
} else {
    Write-Host "Skipping deployment scripts" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Files staged! Review with:" -ForegroundColor Green
Write-Host "  git status" -ForegroundColor Cyan
Write-Host ""
Write-Host "Commit with:" -ForegroundColor Green
Write-Host '  git commit -m "feat: deploy customer portal to Azure production' -ForegroundColor Cyan
Write-Host ''
Write-Host '- Add customer registration and management APIs' -ForegroundColor Cyan
Write-Host '- Fix 8 critical production bugs (policies, claims, navigation)' -ForegroundColor Cyan
Write-Host '- Deploy React portal to Azure Static Web Apps' -ForegroundColor Cyan
Write-Host '- Add SPA routing configuration' -ForegroundColor Cyan
Write-Host '- Configure Cosmos DB permanent access' -ForegroundColor Cyan
Write-Host '- Add comprehensive testing and deployment docs' -ForegroundColor Cyan
Write-Host ''
Write-Host 'Deployment: Container App revision 0000014 verified in production' -ForegroundColor Cyan
Write-Host 'Tested by: User confirmed all functionality working"' -ForegroundColor Cyan
Write-Host ""

Write-Host "Files NOT staged (redundant docs - OK to delete):" -ForegroundColor Yellow
Write-Host "  - CUSTOMER_REGISTRATION_SUMMARY.md" -ForegroundColor Gray
Write-Host "  - DEPLOYMENT_IMPROVEMENTS_SUMMARY.md" -ForegroundColor Gray
Write-Host "  - customer-portal/DEPLOYMENT_COMMANDS.md" -ForegroundColor Gray
Write-Host "  - infrastructure/CUSTOMER_REGISTRATION_GUIDE.md" -ForegroundColor Gray
Write-Host ""
