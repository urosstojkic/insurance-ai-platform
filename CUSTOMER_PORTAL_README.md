# 🌐 Customer Portal - Modern Web UI

## Overview

A beautiful, modern customer-facing web application for the Frontier Insurance AI Platform. Built with React, TypeScript, and Tailwind CSS, this portal provides customers with a seamless experience for applying for insurance, filing claims, and managing their policies.

## ✨ Features

### Customer-Facing Features
- **🏠 Insurance Application**: Apply for Auto, Home, Life, or Health insurance with instant AI-powered quotes
- **📋 FNOL (First Notice of Loss)**: File insurance claims quickly and easily
- **📊 Self-Service Dashboard**: View and track quotes, policies, and claims in real-time
- **📱 Mobile-Responsive**: Fully optimized for desktop, tablet, and mobile devices
- **⚡ Real-Time Updates**: Watch AI agents process your applications with live workflow tracking

### Developer Features
- **🎭 Mock API Mode**: Develop locally without needing a backend (using MSW)
- **🔌 API Switching**: Toggle between mock and Azure APIs via environment variables
- **🔥 Hot Reload**: Lightning-fast development with Vite
- **📝 TypeScript**: Full type safety throughout the application
- **🎨 Modern UI**: Beautiful components built with Tailwind CSS and Radix UI

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm

### Installation

```bash
# Navigate to customer portal
cd customer-portal

# Install dependencies
npm install

# Start development server (uses mock APIs by default)
npm run dev
```

Open http://localhost:3000 in your browser. That's it!

## 📁 Project Structure

```
customer-portal/
├── src/
│   ├── pages/                    # Application pages
│   │   ├── Dashboard.tsx         # Customer dashboard (home)
│   │   ├── InsuranceApplication.tsx  # New business application
│   │   ├── FileClaimPage.tsx     # FNOL claim filing
│   │   ├── QuoteResultPage.tsx   # Quote results with AI workflow
│   │   └── ClaimResultPage.tsx   # Claim status with AI workflow
│   ├── components/ui/            # Reusable UI components
│   ├── mocks/                    # Mock API implementation (MSW)
│   │   ├── handlers.ts           # API mock handlers
│   │   └── browser.ts            # MSW browser setup
│   ├── services/                 # API services
│   │   └── api.service.ts        # API client with mode switching
│   ├── types/                    # TypeScript definitions
│   │   └── api.types.ts          # API type definitions
│   ├── config/                   # Configuration
│   │   └── api.config.ts         # API mode configuration
│   └── lib/                      # Utilities
├── public/                       # Static assets
├── .env                          # Environment configuration
├── README.md                     # Full documentation
├── QUICKSTART.md                 # 5-minute setup guide
├── API_INTEGRATION.md            # API integration guide
└── IMPLEMENTATION_SUMMARY.md     # Implementation details
```

## 🎭 Development Modes

### Mock API Mode (Default)

Perfect for local development and testing without a backend.

```env
VITE_API_MODE=mock
```

**Features:**
- No backend required
- Realistic sample data
- Simulated AI agent workflows
- Configurable response delays
- Full workflow visualization

**What's Mocked:**
- ✅ Quote generation workflow
- ✅ Claims processing workflow  
- ✅ Policy data
- ✅ Claim data
- ✅ Workflow steps with AI agents
- ✅ Sample customer data

### Azure API Mode

Connect to your deployed Azure backend.

```env
VITE_API_MODE=azure
VITE_AZURE_API_URL=https://your-api.azurewebsites.net
```

## 🎨 User Interface

### Pages Implemented

1. **Dashboard** - Customer home page
   - View active policies
   - View recent claims
   - Quick actions (Apply, File Claim)
   - Status cards and tracking

2. **Insurance Application** - New business workflow
   - Personal information form
   - Coverage selection (Auto, Home, Life, Health)
   - Risk factor assessment
   - Instant quote generation
   - Real-time AI processing

3. **File Claim (FNOL)** - Claims submission
   - Policy lookup
   - Incident description
   - Estimated loss amount
   - Real-time claim processing
   - AI agent workflow tracking

4. **Quote Result** - Quote details page
   - Quote summary
   - Coverage details
   - Premium breakdown
   - AI agent workflow timeline
   - Next steps

5. **Claim Result** - Claim status page
   - Claim details
   - Settlement amount
   - Decision status
   - AI agent workflow timeline
   - Processing history

### Design System

- **Colors**: Blue primary theme (customizable via Tailwind config)
- **Typography**: Clean, modern fonts
- **Components**: Radix UI for accessibility
- **Animations**: Smooth transitions and loading states
- **Icons**: Lucide React icons
- **Responsive**: Mobile-first design

## 🔌 API Integration

### Supported Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/health` | GET | Health check |
| `/api/quotes/generate` | POST | Generate insurance quote |
| `/api/claims/process` | POST | Process claim (FNOL) |
| `/api/claims/{id}` | GET | Get claim details |
| `/api/workflows/{id}` | GET | Get workflow execution |
| `/api/workflows/{id}/steps` | GET | Get AI agent workflow steps |
| `/api/customer/policies` | GET | Get customer policies |
| `/api/customer/claims` | GET | Get customer claims |

See `API_INTEGRATION.md` for complete API documentation.

## 🛠️ Technology Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 18.3 | UI framework |
| TypeScript | 5.2 | Type safety |
| Vite | 5.2 | Build tool & dev server |
| Tailwind CSS | 3.4 | Styling |
| Radix UI | Latest | Accessible components |
| React Router | 6.22 | Client-side routing |
| Axios | 1.6 | HTTP client |
| MSW | 2.2 | Mock APIs |
| Lucide React | 0.344 | Icons |

## 📚 Documentation

- **README.md** - Complete project documentation (this file)
- **QUICKSTART.md** - 5-minute setup guide
- **API_INTEGRATION.md** - Detailed API integration guide
- **IMPLEMENTATION_SUMMARY.md** - Implementation details and summary

## 🧪 Testing

### Manual Testing Scenarios

**Test Quote Generation:**
1. Click "Apply for Insurance"
2. Fill form with sample data (John Doe, 30 years old, Auto Insurance)
3. Submit and watch AI agents process
4. View quote results with workflow timeline

**Test Claim Filing:**
1. Click "File a Claim"
2. Describe incident: "Car accident, front bumper damage"
3. Enter estimated amount: $5,000
4. Submit and track AI processing
5. View settlement decision

**Test Dashboard:**
1. View sample policies (2 included in mock data)
2. View claims history
3. Navigate between sections
4. Click items for detailed views

## 🚀 Deployment

### Build for Production

```bash
npm run build
```

Outputs optimized build to `dist/` folder.

### Deployment Targets

**Azure Static Web Apps (Recommended)**
```bash
az staticwebapp create \
  --name frontier-customer-portal \
  --resource-group your-rg
```

**Other Options:**
- Vercel
- Netlify
- AWS S3 + CloudFront
- GitHub Pages
- Any static hosting service

See deployment documentation in the main README.

## ⚙️ Configuration

### Environment Variables

Create a `.env` file:

```env
# API Mode: 'mock' or 'azure'
VITE_API_MODE=mock

# Azure API URL (when using azure mode)
VITE_AZURE_API_URL=https://your-api.azurewebsites.net

# Local API URL (optional)
VITE_LOCAL_API_URL=http://localhost:8000
```

### Customization

**Change Colors:**
Edit `tailwind.config.js` to customize the theme.

**Modify Mock Data:**
Edit `src/mocks/handlers.ts` to change sample data.

**Add Features:**
Create new components in `src/pages/` and add routes in `src/App.tsx`.

## 🤝 Integration with Backend

The portal integrates seamlessly with the existing Frontier Insurance API (`src/api/app.py`).

**Backend Requirements:**
- FastAPI application with CORS enabled
- Endpoints matching the API contract (see API_INTEGRATION.md)
- Proper error handling and validation
- HTTPS in production

**Frontend Configuration:**
1. Set `VITE_API_MODE=azure` in `.env`
2. Set `VITE_AZURE_API_URL` to your backend URL
3. Rebuild: `npm run build`
4. Deploy

## 📦 Scripts

```bash
# Development
npm run dev          # Start dev server with hot reload

# Production
npm run build        # Build for production
npm run preview      # Preview production build

# Code Quality
npm run lint         # Run ESLint
```

## 🎯 Key Features Highlight

### Real-Time AI Workflow Visualization
Watch AI agents work on your requests:
- Quote Agent → Underwriting Agent → Pricing Agent → Policy Admin
- Claims Intake → Fraud Detection → Claims Adjuster → Billing

### Intelligent Form Handling
- Client-side validation
- Real-time feedback
- Auto-formatting (phone, currency)
- Error messages
- Loading states

### Responsive Design
- Mobile-first approach
- Breakpoints: sm (640px), md (768px), lg (1024px)
- Touch-friendly controls
- Optimized layouts per device

## 💡 Tips

### For Local Development
- Use mock mode for fastest development
- Modify mock data to test edge cases
- Check browser console for API logs

### For Production
- Always use `VITE_API_MODE=azure`
- Enable HTTPS
- Set proper CORS headers on backend
- Monitor API performance

### For Customization
- Tailwind classes are used throughout
- Components are modular and reusable
- TypeScript types ensure safety
- Follow existing patterns

## 🔒 Security Notes

- Environment variables prefixed with `VITE_` are exposed to client
- Never put secrets in frontend environment variables
- Use backend for sensitive operations
- Implement authentication/authorization as needed
- Always use HTTPS in production

## 📞 Support

For issues or questions:
1. Check documentation files (README, QUICKSTART, API_INTEGRATION)
2. Review TypeScript types in `src/types/api.types.ts`
3. Check mock API handlers in `src/mocks/handlers.ts`
4. Inspect browser console for errors
5. Review Network tab for API calls

## 🎉 Summary

You now have a complete, production-ready customer portal featuring:

✅ **Insurance Applications** - Instant AI-powered quotes  
✅ **Claims Filing** - FNOL with real-time processing  
✅ **Self-Service Dashboard** - Track everything in one place  
✅ **Mock APIs** - Develop without backend  
✅ **Azure Integration** - Ready for production  
✅ **Modern UI** - Beautiful, responsive design  
✅ **Full Documentation** - Everything you need  

**Ready to use!** Just `npm install && npm run dev` to start.

---

**Next Steps:**
1. Run `npm install` in the `customer-portal` directory
2. Start dev server: `npm run dev`
3. Open http://localhost:3000
4. Explore the features!
5. Read `QUICKSTART.md` for detailed walkthrough

---

*Built with React, TypeScript, and Tailwind CSS*  
*Powered by AI Agents*
