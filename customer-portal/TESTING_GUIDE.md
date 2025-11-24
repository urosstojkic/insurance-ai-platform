# Quick Reference: Testing the Enhanced Workflow UX

## What to Test

### 1. Quote Workflow Visualization
**Steps:**
1. Open http://localhost:3000
2. Click "Get New Quote" button
3. Fill out the insurance application form:
   - Personal Info: Name, Email, Phone, DOB
   - Coverage Type: Auto, Home, or Life
   - Coverage Amount: $100,000+
   - Submit the form
4. **View the enhanced workflow timeline** on the Quote Result page

**What You'll See:**
- ✅ Quote Agent: Premium displayed with $ icon, coverage details, decision badge
- ✅ Underwriting Agent: Risk score with progress bar (35/100), list of favorable factors
- ✅ Pricing Agent: Premium breakdown showing base rate and discounts applied
- ✅ Policy Admin Agent: Documents generated, effective date, next steps

### 2. Claims Workflow Visualization
**Steps:**
1. From Dashboard, click "File New Claim" button
2. Fill out the FNOL (First Notice of Loss) form:
   - Select a policy
   - Describe the incident
   - Enter estimated amount
   - Upload photos (optional)
   - Submit
3. **View the enhanced workflow timeline** on the Claim Result page

**What You'll See:**
- ✅ Claims Intake: Validation results with checkmarks
- ✅ Fraud Detection: Fraud score (15/100) with green progress bar, "Low" risk badge
- ✅ Claims Adjuster: Settlement amount ($4,500), detailed findings, next steps
- ✅ Billing & Payment: Payment method, expected delivery date

### 3. Dashboard with Mock Data
**Steps:**
1. Navigate to http://localhost:3000/dashboard
2. Login as: john.doe@example.com

**What You'll See:**
- ✅ 3 Active Policies: Auto ($100K), Home ($250K), Life ($500K)
- ✅ 2 Recent Claims: 
  - Approved auto claim ($2,250 settlement)
  - Processing home claim ($5,000 estimate)

## Visual Improvements

### Before (Old JSON Display)
```
┌─────────────────────────────────┐
│ {"fraud_score": 15,             │
│  "risk_level": "Low",           │
│  "flags": [],                   │
│  "recommendation": "Pro..."}    │
└─────────────────────────────────┘
```

### After (New UI Components)
```
┌─────────────────────────────────┐
│ 🔶 Fraud Risk Score             │
│ 15/100 ▰▰▱▱▱▱▱▱▱▱ (green)      │
│                                 │
│ ✅ Low Risk                     │
│                                 │
│ Recommendation:                 │
│ Proceed with standard process   │
└─────────────────────────────────┘
```

## Key Features to Notice

### 1. Color-Coded Status Badges
- 🟢 Green: Approved/Completed
- 🔴 Red: Denied/Failed
- 🟡 Yellow: Under Review
- 🟠 Orange: Investigating

### 2. Visual Progress Bars
- Fraud scores (0-100)
- Risk scores (0-100)
- Colors change based on value:
  - 0-40: Green (low risk)
  - 41-70: Orange (medium risk)
  - 71-100: Red (high risk)

### 3. Icon Enhancement
- 💵 Dollar signs for amounts
- 🛡️ Shields for coverage
- 📄 Documents for policies
- ⚠️ Alerts for warnings
- ✅ Checks for success

### 4. Formatted Lists
- Risk factors shown as bullet points
- Discounts applied displayed clearly
- Documents generated listed properly

## Troubleshooting

If you don't see the new UI:
1. **Hard refresh**: Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)
2. **Check console**: Open DevTools (F12) and look for errors
3. **Restart dev server**: 
   ```bash
   cd customer-portal
   npm run dev
   ```
4. **Clear browser cache**: Settings → Clear browsing data

## Compare With Real Data

Once you connect to Azure backend:
1. Change `.env` file: `VITE_API_MODE=azure`
2. Set Azure endpoint: `VITE_API_BASE_URL=https://your-api.azurewebsites.net`
3. Restart dev server
4. The same beautiful UI will display real agent outputs!

## Development Notes

- **Mock API Mode**: Uses MSW (Mock Service Worker) for local development
- **Auto-reload**: Vite HMR updates changes instantly without full page reload
- **TypeScript**: Full type safety for all agent outputs
- **Responsive**: Works on mobile, tablet, and desktop

## Next Steps

After verifying the enhanced UX:
1. ✅ Test quote generation flow
2. ✅ Test claim filing flow
3. ✅ Review all agent step visualizations
4. ✅ Test on mobile viewport (DevTools → Toggle device toolbar)
5. ✅ Prepare for Azure backend integration
