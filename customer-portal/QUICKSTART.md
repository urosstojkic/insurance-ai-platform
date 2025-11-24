# Customer Portal - Quick Start Guide

Get the Frontier Insurance Customer Portal running in 5 minutes!

## ⚡ Quick Start

### 1. Install Dependencies
```bash
cd customer-portal
npm install
```

### 2. Start Development Server
```bash
npm run dev
```

### 3. Open Browser
Navigate to **http://localhost:3000**

That's it! The portal is now running in **mock mode** with realistic sample data.

## 🎯 Try It Out

### Test Insurance Application
1. Click **"Apply for Insurance"** on the dashboard
2. Fill in the form with sample data:
   - Name: John Doe
   - Age: 30
   - Email: john@example.com
   - Phone: (555) 123-4567
   - Coverage: Auto Insurance, $100,000
3. Click **"Get Instant Quote"**
4. Watch the AI agents process your application
5. View your quote results!

### Test Filing a Claim
1. Click **"File a Claim"** on the dashboard
2. Describe an incident:
   - Description: "Car accident on Main Street. Front bumper damaged."
   - Estimated Amount: $5,000
3. Click **"Submit Claim"**
4. Watch AI agents process (intake → fraud detection → adjudication → payment)
5. View your claim settlement!

### Explore the Dashboard
- View your policies (2 sample policies included)
- Track claim status
- See workflow processing steps
- All data persists during your session

## 🎭 Mock API Mode (Default)

The portal runs with **mock APIs by default**. This means:
- ✅ No backend required
- ✅ Realistic sample data
- ✅ Simulated AI agent processing
- ✅ Full workflow visualization
- ✅ Perfect for development and demos

All mock data is defined in `src/mocks/handlers.ts`.

## 🔌 Connect to Real Azure API (Optional)

To connect to your deployed Azure backend:

1. Create a `.env` file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env`:
   ```env
   VITE_API_MODE=azure
   VITE_AZURE_API_URL=https://your-api.azurewebsites.net
   ```

3. Restart dev server:
   ```bash
   npm run dev
   ```

## 📁 Project Structure

```
customer-portal/
├── src/
│   ├── pages/              # Main application pages
│   │   ├── Dashboard.tsx
│   │   ├── InsuranceApplication.tsx
│   │   ├── FileClaimPage.tsx
│   │   ├── QuoteResultPage.tsx
│   │   └── ClaimResultPage.tsx
│   ├── components/ui/      # Reusable UI components
│   ├── mocks/             # Mock API handlers
│   ├── services/          # API client
│   └── types/             # TypeScript types
├── .env                   # Environment config
└── package.json
```

## 🛠️ Common Commands

```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Run linter
npm run lint
```

## 🎨 Features Included

### Pages
- ✅ Customer Dashboard (home page)
- ✅ Insurance Application Form
- ✅ File Claim (FNOL) Form
- ✅ Quote Result with AI Workflow
- ✅ Claim Result with AI Workflow

### Functionality
- ✅ Form validation
- ✅ Real-time workflow tracking
- ✅ Mobile-responsive design
- ✅ Loading states & animations
- ✅ Error handling
- ✅ Mock API integration
- ✅ Azure API ready

### AI Agent Workflows Visualized
- **Quote Workflow**: Quote Agent → Underwriting → Pricing → Policy Admin
- **Claims Workflow**: Claims Intake → Fraud Detection → Adjuster → Billing

## 💡 Development Tips

### Modify Mock Data
Edit `src/mocks/handlers.ts` to customize:
- Sample policies
- Mock claim responses
- Workflow steps
- API response delays

### Add New Pages
1. Create component in `src/pages/`
2. Add route in `src/App.tsx`
3. Update navigation

### Customize Styling
- Global styles: `src/index.css`
- Tailwind config: `tailwind.config.js`
- Components use Tailwind utility classes

### Debug API Calls
Open browser DevTools → Network tab to see:
- Mock API requests (intercepted by MSW)
- Request/response payloads
- Processing times

## 🚀 Next Steps

1. **Customize the UI**: Update colors, logos, and branding
2. **Add Features**: Implement document upload, chat support, etc.
3. **Connect to Azure**: Switch to production API when ready
4. **Deploy**: Build and deploy to Azure Static Web Apps, Vercel, or Netlify

## ❓ Troubleshooting

### Port 3000 already in use?
Change the port in `vite.config.ts`:
```typescript
server: {
  port: 3001,  // Use different port
}
```

### Mock APIs not working?
Check:
1. `.env` has `VITE_API_MODE=mock`
2. Browser console for MSW initialization message
3. Network tab shows `[MSW]` in request names

### Build errors?
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

## 📚 Learn More

- Full documentation: `README.md`
- API types: `src/types/api.types.ts`
- Mock handlers: `src/mocks/handlers.ts`
- API client: `src/services/api.service.ts`

---

**Happy Coding! 🎉**
