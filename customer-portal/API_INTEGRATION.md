# API Integration Guide

This guide explains how to integrate the Customer Portal with backend APIs (mock or Azure).

## 🔌 API Configuration

The portal supports two modes:
- **Mock Mode**: Uses MSW (Mock Service Worker) for local development
- **Azure Mode**: Connects to real Azure-deployed backend

Configuration is managed via environment variables in `.env`:

```env
# Mock mode (default - no backend needed)
VITE_API_MODE=mock

# Azure mode (production)
VITE_API_MODE=azure
VITE_AZURE_API_URL=https://your-api.azurewebsites.net
```

## 🎭 Mock API Implementation

### How It Works

The mock API uses MSW (Mock Service Worker) to intercept HTTP requests in the browser and return mock responses.

**Benefits:**
- No backend required for development
- Realistic response delays
- Full workflow simulation
- Easy to modify test data

### Mock API Handlers

Location: `src/mocks/handlers.ts`

```typescript
import { http, HttpResponse, delay } from 'msw';

export const handlers = [
  // Generate Quote
  http.post('/api/quotes/generate', async ({ request }) => {
    await delay(2000); // Simulate processing
    
    const body = await request.json();
    // Return realistic mock data
    return HttpResponse.json({
      workflow_id: 'QTE-20241124...',
      status: 'completed',
      result: { /* quote data */ }
    });
  }),
  
  // Process Claim
  http.post('/api/claims/process', async ({ request }) => {
    await delay(2500);
    // Return claim result
  }),
  
  // More handlers...
];
```

### Customize Mock Data

Edit `src/mocks/handlers.ts` to:
1. Change response data
2. Add new endpoints
3. Simulate errors
4. Adjust delays

Example - Add error simulation:
```typescript
http.post('/api/quotes/generate', async ({ request }) => {
  const body = await request.json();
  
  // Simulate error for specific condition
  if (body.customer_info.age < 18) {
    return HttpResponse.json(
      { error: 'Must be 18 or older' },
      { status: 400 }
    );
  }
  
  // Normal response
  return HttpResponse.json({ /* success */ });
});
```

## 🌐 Azure API Integration

### Prerequisites

Your Azure API must expose these endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/health` | GET | Health check |
| `/api/quotes/generate` | POST | Generate quote |
| `/api/claims/process` | POST | Process claim |
| `/api/claims/{id}` | GET | Get claim details |
| `/api/workflows/{id}` | GET | Get workflow |
| `/api/workflows/{id}/steps` | GET | Get workflow steps |
| `/api/customer/policies` | GET | Get customer policies |
| `/api/customer/claims` | GET | Get customer claims |

### Request/Response Schemas

All schemas are typed in `src/types/api.types.ts`.

#### Generate Quote Request
```typescript
POST /api/quotes/generate
Content-Type: application/json

{
  "customer_info": {
    "name": "John Doe",
    "age": 30,
    "email": "john@example.com",
    "phone": "(555) 123-4567",
    "address": "123 Main St",
    "occupation": "Engineer",
    "creditScore": 750,
    "maritalStatus": "married",
    "priorClaimsCount": 0,
    "yearsClaimFree": 5
  },
  "coverage_type": "Auto",
  "coverage_amount": 100000
}
```

#### Quote Response
```typescript
{
  "workflow_id": "QTE-20241124123456",
  "status": "completed",
  "message": "Quote generated successfully",
  "result": {
    "quote": {
      "quote_id": "QTE-20241124123456",
      "customer_name": "John Doe",
      "coverage_type": "Auto",
      "coverage_amount": "$100,000",
      "annual_premium": "$1,250.00",
      "monthly_premium": "$104.17",
      "risk_classification": "Preferred",
      "coverage_details": ["Liability", "Collision"],
      "exclusions": [],
      "quote_expiration_date": "2024-12-24",
      "next_steps": "Review and proceed"
    },
    "policy_number": "QTE-20241124123456"
  },
  "timestamp": "2024-11-24T12:34:56Z"
}
```

#### Process Claim Request
```typescript
POST /api/claims/process
Content-Type: application/json

{
  "description": "Car accident on Main St. Front bumper damaged.\n\nIncident Date: 2024-11-20",
  "policy_number": "POL-2024-00001",
  "customer_name": "John Doe",
  "estimated_amount": 5000
}
```

#### Claim Response
```typescript
{
  "workflow_id": "CLM-20241124123456",
  "status": "completed",
  "message": "Claim processed successfully",
  "result": {
    "claim_number": "CLM-20241124123456",
    "decision": "APPROVE",
    "settlement_amount": "$4,500.00",
    "fraud_score": 15,
    "intake": {
      "severity": "Moderate",
      "routing_decision": "Standard"
    }
  },
  "timestamp": "2024-11-24T12:34:56Z"
}
```

### CORS Configuration

Your Azure API must allow requests from the portal domain:

```python
# FastAPI example
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Local development
        "https://your-portal.azurestaticapps.net",  # Production
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Authentication (Optional)

To add authentication:

1. **Update API client** (`src/services/api.service.ts`):
```typescript
class ApiClient {
  private getAuthHeaders() {
    const token = localStorage.getItem('auth_token');
    return token ? { Authorization: `Bearer ${token}` } : {};
  }

  async generateQuote(request: QuoteRequest) {
    const response = await this.client.post('/quotes/generate', request, {
      headers: this.getAuthHeaders()
    });
    return response.data;
  }
}
```

2. **Add login page** and store token on successful authentication

## 🔍 API Client Service

Location: `src/services/api.service.ts`

The API client automatically handles:
- Mode switching (mock vs Azure)
- Request/response logging
- Error handling
- TypeScript type safety

```typescript
import { apiClient } from '@/services/api.service';

// Usage in components
const handleSubmit = async () => {
  try {
    const response = await apiClient.generateQuote(quoteRequest);
    console.log('Quote:', response);
  } catch (error) {
    console.error('Error:', error);
  }
};
```

## 🧪 Testing API Integration

### Test with Mock APIs

1. Set `.env`: `VITE_API_MODE=mock`
2. Start dev server: `npm run dev`
3. Open browser DevTools → Network tab
4. Submit a form
5. Verify mock response in Network tab (marked with `[MSW]`)

### Test with Azure APIs

1. Deploy backend to Azure
2. Set `.env`:
   ```env
   VITE_API_MODE=azure
   VITE_AZURE_API_URL=https://your-api.azurewebsites.net
   ```
3. Start dev server: `npm run dev`
4. Submit a form
5. Verify real HTTP request to Azure in Network tab

### Debug API Issues

**Mock mode not working?**
- Check browser console for MSW initialization
- Verify `.env` has `VITE_API_MODE=mock`
- Check `src/mocks/handlers.ts` for matching endpoint

**Azure mode not working?**
- Verify API URL is correct
- Check CORS configuration on backend
- Verify API is deployed and accessible
- Check browser console for errors
- Review Network tab for failed requests

## 📊 API Response Format

All API responses follow this format:

```typescript
interface WorkflowResponse {
  workflow_id: string;        // Unique workflow ID
  status: string;             // 'completed', 'failed', 'processing'
  result?: any;               // Workflow result data
  message: string;            // Human-readable message
  timestamp: string;          // ISO 8601 timestamp
}
```

Workflow steps format:
```typescript
interface WorkflowStep {
  execution_id: string;
  step_number: number;
  agent_name: string;
  agent_type: string;
  input_summary: string;
  output_data: any;
  status: 'completed' | 'failed' | 'running';
  started_at: string;
  completed_at: string;
  duration_ms: number;
}
```

## 🚀 Production Deployment

### Environment Variables in Production

Set these in your deployment platform:

**Azure Static Web Apps:**
```bash
az staticwebapp appsettings set \
  --name frontier-portal \
  --setting-names \
    VITE_API_MODE=azure \
    VITE_AZURE_API_URL=https://your-api.azurewebsites.net
```

**Vercel:**
```bash
vercel env add VITE_API_MODE
# Enter: azure

vercel env add VITE_AZURE_API_URL
# Enter: https://your-api.azurewebsites.net
```

**Netlify:**
Add in Netlify UI under Site Settings → Environment Variables

### Build-Time vs Runtime Variables

Vite environment variables are **build-time** only (prefix: `VITE_`).

For runtime config, create a config endpoint:
```typescript
// Backend endpoint
GET /api/config
{
  "apiBaseUrl": "https://...",
  "features": { ... }
}

// Fetch in app
useEffect(() => {
  fetch('/api/config').then(r => r.json())
    .then(config => setApiUrl(config.apiBaseUrl));
}, []);
```

## 🔐 Security Considerations

1. **Never expose secrets** in frontend environment variables
2. **Use HTTPS** for all API communications in production
3. **Implement authentication** for sensitive operations
4. **Validate all inputs** on the backend
5. **Use CORS** properly to restrict origins
6. **Rate limit** API endpoints
7. **Sanitize user data** before displaying

---

For more details, see:
- API Types: `src/types/api.types.ts`
- Mock Handlers: `src/mocks/handlers.ts`
- API Client: `src/services/api.service.ts`
- Main README: `README.md`
