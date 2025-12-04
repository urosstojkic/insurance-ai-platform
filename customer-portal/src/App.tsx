import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import InsuranceApplication from './pages/InsuranceApplication';
import FileClaimPage from './pages/FileClaimPage';
import QuoteResultPage from './pages/QuoteResultPage';
import ClaimResultPage from './pages/ClaimResultPage';
import RegisterPage from './pages/RegisterPage';
import DemoGatePage from './pages/DemoGatePage';
import SignInPage from './pages/SignInPage';
import { DemoGuard } from './components/DemoGuard';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public route - Demo password gate */}
        <Route path="/" element={<DemoGatePage />} />
        
        {/* Protected routes - require demo password */}
        <Route path="/register" element={<DemoGuard><RegisterPage /></DemoGuard>} />
        <Route path="/signin" element={<DemoGuard><SignInPage /></DemoGuard>} />
        <Route path="/dashboard" element={<DemoGuard><Dashboard /></DemoGuard>} />
        <Route path="/apply" element={<DemoGuard><InsuranceApplication /></DemoGuard>} />
        <Route path="/file-claim" element={<DemoGuard><FileClaimPage /></DemoGuard>} />
        <Route path="/quote-result/:workflowId" element={<DemoGuard><QuoteResultPage /></DemoGuard>} />
        <Route path="/claim-result/:workflowId" element={<DemoGuard><ClaimResultPage /></DemoGuard>} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
