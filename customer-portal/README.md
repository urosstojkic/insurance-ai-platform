# Frontier Insurance - Customer Portal

A modern, AI-powered customer-facing web UI for the Frontier Insurance AI Platform. This portal enables customers to apply for insurance, file claims (FNOL), and manage their policies and claims through an intuitive, mobile-friendly interface.

![Built with React](https://img.shields.io/badge/React-18.3-blue)
![TypeScript](https://img.shields.io/badge/TypeScript-5.2-blue)
![Vite](https://img.shields.io/badge/Vite-5.2-purple)
![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-cyan)

## 🚀 Features

### For Customers
- **🏠 Insurance Application**: Apply for Auto, Home, Life, or Health insurance with instant AI-powered quotes
- **📋 FNOL (First Notice of Loss)**: File claims quickly and easily
- **📊 Self-Service Dashboard**: View and track quotes, policies, and claims
- **📱 Mobile-Friendly**: Fully responsive design for all devices
- **⚡ Real-Time Updates**: Live workflow progress tracking powered by AI agents

### For Developers
- **🎭 Mock API Mode**: Local development with realistic mock data (MSW)
- **🔌 Easy API Switching**: Toggle between mock and Azure APIs with environment variables
- **🔥 Hot Reload**: Fast development with Vite
- **🎨 Modern UI Components**: Beautiful components built with Radix UI and Tailwind CSS
- **📝 TypeScript**: Full type safety throughout the application

## 🏗️ Architecture

### Technology Stack
- **Frontend Framework**: React 18 with TypeScript
- **Build Tool**: Vite (ultra-fast HMR and build)
- **Styling**: Tailwind CSS + shadcn/ui components
- **Routing**: React Router v6
- **API Client**: Axios with environment-based configuration
- **Mock APIs**: MSW (Mock Service Worker) for local development
- **State Management**: React hooks (useState, useEffect)

### Project Structure
```
customer-portal/
├── public/                      # Static assets
│   └── mockServiceWorker.js    # MSW service worker
├── src/
│   ├── components/             # Reusable UI components
│   │   └── ui/                # shadcn/ui components
│   ├── config/                # Configuration files
│   │   └── api.config.ts      # API mode switching
│   ├── lib/                   # Utility functions
│   │   └── utils.ts           # Helper functions
│   ├── mocks/                 # Mock API setup
│   │   ├── browser.ts         # MSW browser setup
│   │   └── handlers.ts        # API mock handlers
│   ├── pages/                 # Application pages
│   │   ├── Dashboard.tsx      # Customer dashboard
│   │   ├── InsuranceApplication.tsx
│   │   ├── FileClaimPage.tsx
│   │   ├── QuoteResultPage.tsx
│   │   └── ClaimResultPage.tsx
│   ├── services/              # API services
│   │   └── api.service.ts     # API client
│   ├── types/                 # TypeScript definitions
│   │   └── api.types.ts       # API type definitions
│   ├── App.tsx                # Main app component
│   ├── main.tsx               # Entry point
│   └── index.css              # Global styles
├── .env                       # Environment variables (local)
├── .env.example               # Environment template
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## 🛠️ Setup & Installation

### Prerequisites
- Node.js 18+ and npm (or yarn/pnpm)
- (Optional) Access to the Azure-deployed Frontier Insurance API

### Installation Steps

1. **Navigate to the customer portal directory**
   ```bash
   cd customer-portal
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment variables**
   ```bash
   # Copy the example environment file
   cp .env.example .env
   
   # Edit .env and set your API mode
   # For local development with mock APIs (recommended):
   VITE_API_MODE=mock
   
   # For connecting to Azure deployment:
   VITE_API_MODE=azure
   VITE_AZURE_API_URL=https://your-azure-api.azurewebsites.net
   ```

4. **Start the development server**
   ```bash
   npm run dev
   ```

5. **Open your browser**
   - Navigate to http://localhost:3000
   - The app will automatically reload when you make changes

## 🎭 Local Development with Mock APIs

The customer portal includes a complete mock API implementation using MSW (Mock Service Worker), allowing you to develop and test the UI without needing a backend.

### Mock API Features
- ✅ Realistic response data matching production API schemas
- ✅ Simulated processing delays (2-3 seconds)
- ✅ Full workflow simulation with agent steps
- ✅ Persistent mock data during session
- ✅ Error handling and edge cases

### Mock Data Included
- Sample insurance policies (Auto, Home)
- Mock workflow executions (quotes, claims)
- Simulated agent processing steps
- Mock customer data

### Using Mock Mode
Mock mode is enabled by default. To verify:

```typescript
// In .env
VITE_API_MODE=mock
```

When you submit a quote or claim, the mock API will:
1. Accept your request
2. Simulate AI agent processing (2-3 seconds)
3. Return realistic structured responses
4. Track workflow steps

## 🔌 Switching to Azure API

To connect to the real Azure-deployed backend:

1. **Update `.env` file**
   ```env
   VITE_API_MODE=azure
   VITE_AZURE_API_URL=https://your-actual-api-url.azurewebsites.net
   ```

2. **Restart the development server**
   ```bash
   npm run dev
   ```

The API client will automatically switch to making real HTTP requests to your Azure deployment.

## 📱 User Flows

### 1. Apply for Insurance (New Business)
```
Dashboard → Apply for Insurance → Fill Application Form → Submit
→ View Processing Steps → View Quote → Accept/Proceed
```

**Features:**
- Personal information collection
- Coverage type selection (Auto, Home, Life, Health)
- Risk factor assessment
- Instant quote generation
- Real-time AI agent workflow tracking

### 2. File a Claim (FNOL)
```
Dashboard → File a Claim → Describe Incident → Submit
→ View Processing Steps → View Claim Status → Settlement Details
```

**Features:**
- Policy number lookup (optional)
- Incident description
- Loss amount estimation
- Real-time fraud detection
- Automated claims adjudication
- Settlement tracking

### 3. Self-Service Portal
```
Dashboard → View Policies & Claims → Track Status → Manage Information
```

**Features:**
- View active policies
- Track quote status
- Monitor claim progress
- View settlement details
- Access historical data

## 🎨 UI/UX Highlights

- **Modern Design**: Clean, professional interface using Tailwind CSS
- **Mobile-First**: Fully responsive on all screen sizes
- **Accessibility**: ARIA-compliant components from Radix UI
- **Loading States**: Smooth animations and feedback
- **Error Handling**: User-friendly error messages
- **Progress Tracking**: Real-time workflow visualization
- **Card-Based Layout**: Easy-to-scan information hierarchy

## 🔧 Development Commands

```bash
# Install dependencies
npm install

# Start development server (with hot reload)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Run linter
npm run lint
```

## 🧪 Testing the Application

### Test Scenarios

#### 1. Test Insurance Application
- Navigate to "Apply for Insurance"
- Fill in sample data:
  - Name: John Doe
  - Age: 30
  - Email: john@example.com
  - Coverage: Auto, $100,000
- Submit and watch AI agents process
- View generated quote

#### 2. Test FNOL (Claims)
- Navigate to "File a Claim"
- Enter claim details:
  - Description: "Accident on Main St, front bumper damage"
  - Estimated Amount: $5,000
- Submit and track processing
- View settlement decision

#### 3. Test Dashboard
- View mock policies and claims
- Click on items to see details
- Navigate between sections

## 🚀 Deployment

### Build for Production
```bash
npm run build
```

This creates an optimized production build in the `dist/` folder.

### Deploy to Azure Static Web Apps

1. **Create Azure Static Web App**
   ```bash
   az staticwebapp create \
     --name frontier-customer-portal \
     --resource-group your-rg \
     --location eastus \
     --sku Free
   ```

2. **Configure build settings**
   - App location: `/customer-portal`
   - API location: (leave empty)
   - Output location: `dist`

3. **Set environment variables in Azure**
   ```
   VITE_API_MODE=azure
   VITE_AZURE_API_URL=https://your-backend-api.azurewebsites.net
   ```

4. **Deploy**
   ```bash
   # Via GitHub Actions (recommended)
   # Or manual deployment
   az staticwebapp deploy \
     --name frontier-customer-portal \
     --resource-group your-rg \
     --source ./dist
   ```

### Deploy to Other Platforms

The app is a standard Vite/React SPA and can be deployed to:
- **Vercel**: `vercel deploy`
- **Netlify**: `netlify deploy --prod`
- **AWS S3 + CloudFront**
- **Any static hosting service**

## 🔐 API Integration Details

### Endpoints Used

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/health` | GET | Health check |
| `/api/quotes/generate` | POST | Generate insurance quote |
| `/api/claims/process` | POST | Process claim (FNOL) |
| `/api/claims/{id}` | GET | Get claim details |
| `/api/workflows/{id}` | GET | Get workflow execution |
| `/api/workflows/{id}/steps` | GET | Get workflow agent steps |
| `/api/customer/policies` | GET | Get customer policies |
| `/api/customer/claims` | GET | Get customer claims |

### Request/Response Types

All types are defined in `src/types/api.types.ts` with full TypeScript support.

Example:
```typescript
// Quote Request
interface QuoteRequest {
  customer_info: {
    name: string;
    age: number;
    email: string;
    // ... more fields
  };
  coverage_type: 'Auto' | 'Home' | 'Life' | 'Health';
  coverage_amount?: number;
}

// Workflow Response
interface WorkflowResponse {
  workflow_id: string;
  status: string;
  result?: any;
  message: string;
  timestamp: string;
}
```

## 🤝 Contributing

### Code Style
- Use TypeScript for all new components
- Follow React best practices
- Use functional components with hooks
- Maintain mobile-first responsive design
- Add proper error handling

### Component Guidelines
- Use shadcn/ui components when possible
- Keep components focused and reusable
- Add proper TypeScript types
- Include loading and error states

## 📞 Support

For issues or questions:
1. Check existing documentation
2. Review the mock API handlers for expected data formats
3. Test with mock APIs first before connecting to Azure
4. Check browser console for errors

## 📄 License

Copyright (c) Microsoft Corporation. All rights reserved.

---

**Built with ❤️ using React, TypeScript, and Tailwind CSS**
