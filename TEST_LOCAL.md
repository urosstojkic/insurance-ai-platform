# Local Testing Guide

## Quick Local Test (Before Deploying)

### 1. Test Backend Locally

```powershell
# Start local backend
cd C:\Users\urstojki\insurance-ai-platform
# If venv is active, deactivate it first:
deactivate
# Then run backend with global Python:
python -m uvicorn src.api.app:app --reload --port 8000
```

Test endpoints:
```powershell
# Health check
Invoke-RestMethod http://localhost:8000/health

# Test customer policies (should filter by email)
Invoke-RestMethod "http://localhost:8000/api/customer/policies?customer_id=test@example.com"
```

### 2. Test Frontend Locally

```powershell
# Terminal 1: Start backend (if not already running)
cd C:\Users\urstojki\insurance-ai-platform
python -m uvicorn src.api.app:app --reload --port 8000

# Terminal 2: Start frontend with REAL API
cd C:\Users\urstojki\insurance-ai-platform\customer-portal
$env:VITE_USE_MOCKS="false"
$env:VITE_API_URL="http://localhost:8000/api"
npm run dev
```

Visit: http://localhost:5173

### 3. Test Frontend with Mock Data

```powershell
cd C:\Users\urstojki\insurance-ai-platform\customer-portal
$env:VITE_USE_MOCKS="true"
npm run dev
```

**Note about Mock Mode:**
- Mock data is stored in-memory and resets on page refresh
- New policies/claims created during testing will disappear on refresh
- This is expected behavior for mocks - they're for UI testing only
- For persistent testing, use Real API mode (option 2) with local backend

## Verify Deployed Versions

### Backend Version Check

```powershell
# Check active revision
az containerapp revision list --name frontier-app-dev --resource-group frontier-insurance-dev-rg --query "[0].{name:name, image:properties.template.containers[0].image, active:properties.active, createdTime:properties.createdTime}" -o table

# Check latest image tag
az acr repository show-tags --name frontieracr5117 --repository frontier-insurance --orderby time_desc --top 1 -o tsv

# Test live API
Invoke-RestMethod "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/health"
```

### Frontend Version Check

```powershell
# Check if staticwebapp.config.json exists
Invoke-RestMethod "https://salmon-water-0b765e81e.3.azurestaticapps.net/staticwebapp.config.json"

# Check deployment history
az staticwebapp show --name <static-app-name> --resource-group frontier-insurance-dev-rg --query "{name:name, buildProperties:buildProperties}" -o json
```

### Force Cache Refresh

```powershell
# Frontend: Hard refresh browser
# Chrome/Edge: Ctrl+Shift+R
# Or: Open DevTools > Network tab > Disable cache > F5

# Backend: No caching - changes are immediate
```

## Common Issues

### Issue: Changes not appearing after deployment

**Frontend:**
1. Check if dist folder has your changes: `ls C:\Users\urstojki\insurance-ai-platform\customer-portal\dist`
2. Verify staticwebapp.config.json is in dist
3. Hard refresh browser (Ctrl+Shift+R)
4. Check deployment went to `production` not `preview`

**Backend:**
1. Check Container App revision number increased
2. Check image timestamp is recent
3. View Container App logs for errors

### Issue: 404 on page refresh

**Cause:** staticwebapp.config.json not deployed

**Fix:**
1. Ensure file is in `public/` folder (not root)
2. Rebuild: `npm run build`
3. Verify in dist: `Test-Path .\dist\staticwebapp.config.json`
4. Redeploy

### Issue: Policies not showing

**Cause:** Backend not filtering by customer_id

**Test:**
```powershell
# Should return only policies for that email
$response = Invoke-RestMethod "https://frontier-app-dev.blueflower-611629b9.westus2.azurecontainerapps.io/api/customer/policies?customer_id=YOUR_EMAIL"
$response.policies
```

## Faster Development Cycle

Instead of deploying every change:

1. **Develop locally** with `npm run dev` and local backend
2. **Test thoroughly** with your test customer
3. **Only deploy** when everything works locally
4. **Verify deployment** with above commands
