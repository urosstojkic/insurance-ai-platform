# 🚀 Customer Portal - Quick Reference

## Installation & Setup

```bash
cd customer-portal
npm install
npm run dev
```

Open: **http://localhost:3000**

## Key Files

| File | Purpose |
|------|---------|
| `src/pages/Dashboard.tsx` | Home page |
| `src/pages/InsuranceApplication.tsx` | Apply for insurance |
| `src/pages/FileClaimPage.tsx` | File claims (FNOL) |
| `src/mocks/handlers.ts` | Mock API data |
| `src/services/api.service.ts` | API client |
| `.env` | Environment config |

## Environment Modes

### Mock Mode (Default - No Backend Needed)
```env
VITE_API_MODE=mock
```

### Azure Mode (Production)
```env
VITE_API_MODE=azure
VITE_AZURE_API_URL=https://your-api.azurewebsites.net
```

## Common Commands

```bash
npm run dev      # Start dev server
npm run build    # Build for production
npm run preview  # Preview build
npm run lint     # Check code
```

## Features

- ✅ Insurance Application Form
- ✅ FNOL Claims Filing
- ✅ Customer Dashboard
- ✅ Quote Results with AI Workflow
- ✅ Claim Status with AI Workflow
- ✅ Mock APIs (MSW)
- ✅ Mobile Responsive
- ✅ Real-time Updates

## Test Workflows

### Quote
1. Go to "Apply for Insurance"
2. Fill form (Name: John Doe, Age: 30, Auto Insurance)
3. Submit → Watch AI agents → View quote

### Claim
1. Go to "File a Claim"  
2. Describe incident + amount ($5,000)
3. Submit → Watch AI agents → View settlement

## API Endpoints

```
POST /api/quotes/generate       # Generate quote
POST /api/claims/process        # Process claim
GET  /api/workflows/{id}        # Get workflow
GET  /api/workflows/{id}/steps  # Get AI steps
GET  /api/customer/policies     # Get policies
GET  /api/customer/claims       # Get claims
```

## Tech Stack

- React 18 + TypeScript
- Vite (build tool)
- Tailwind CSS (styling)
- MSW (mock APIs)
- Radix UI (components)

## Documentation

- `README.md` - Complete docs
- `QUICKSTART.md` - 5-min guide
- `API_INTEGRATION.md` - API details
- `IMPLEMENTATION_SUMMARY.md` - Summary

## Customization

**Colors**: Edit `tailwind.config.js`  
**Mock Data**: Edit `src/mocks/handlers.ts`  
**Routes**: Edit `src/App.tsx`  

## Deployment

```bash
# Build
npm run build

# Deploy to Azure Static Web Apps
az staticwebapp create --name portal --resource-group rg

# Or Vercel
vercel deploy

# Or Netlify
netlify deploy --prod
```

## Troubleshooting

**Mock APIs not working?**
- Check `.env` has `VITE_API_MODE=mock`
- Check browser console for MSW message

**Port already in use?**
- Change port in `vite.config.ts`

**Build errors?**
```bash
rm -rf node_modules package-lock.json
npm install
```

## Quick Links

- Dev Server: http://localhost:3000
- Docs: `customer-portal/README.md`
- Types: `src/types/api.types.ts`
- Mocks: `src/mocks/handlers.ts`

---

**Ready to go!** 🎉
