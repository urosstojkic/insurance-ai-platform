import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import InsuranceApplication from './pages/InsuranceApplication';
import FileClaimPage from './pages/FileClaimPage';
import QuoteResultPage from './pages/QuoteResultPage';
import ClaimResultPage from './pages/ClaimResultPage';
import RegisterPage from './pages/RegisterPage';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<RegisterPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/apply" element={<InsuranceApplication />} />
        <Route path="/file-claim" element={<FileClaimPage />} />
        <Route path="/quote-result/:workflowId" element={<QuoteResultPage />} />
        <Route path="/claim-result/:workflowId" element={<ClaimResultPage />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
