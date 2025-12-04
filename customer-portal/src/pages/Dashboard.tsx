import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { apiClient } from '@/services/api.service';
import { Shield, FileText, AlertCircle, Plus, User, CheckCircle, XCircle, Search, Clock } from 'lucide-react';
import type { Policy, Claim } from '@/types/api.types';
import { formatCurrency, formatDate } from '@/lib/utils';
import { DashboardSkeleton } from '@/components/DashboardSkeleton';
import { StatsOverview } from '@/components/StatsOverview';
import { EmptyState } from '@/components/EmptyState';

export default function Dashboard() {
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(true);
  const [policies, setPolicies] = useState<Policy[]>([]);
  const [claims, setClaims] = useState<Claim[]>([]);
  const [customer, setCustomer] = useState<any>(null);

  useEffect(() => {
    // Load customer from localStorage
    const storedCustomer = localStorage.getItem('currentCustomer');
    if (storedCustomer) {
      const customerData = JSON.parse(storedCustomer);
      setCustomer(customerData);
    } else {
      // Redirect to sign-in if no customer found
      navigate('/signin');
      return;
    }
  }, [navigate]);

  useEffect(() => {
    if (customer) {
      loadData();
    }
  }, [customer]);

  const loadData = async () => {
    if (!customer) return;
    
    setIsLoading(true);
    try {
      const [policiesData, claimsData] = await Promise.all([
        apiClient.getCustomerPolicies(customer.email),
        apiClient.getCustomerClaims(customer.email),
      ]);
      setPolicies(policiesData);
      setClaims(claimsData);
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('currentCustomer');
    // Clear demo access and redirect to gate
    sessionStorage.removeItem('demoAccess');
    navigate('/');
  };

  const getStatusBadge = (status: string) => {
    const styles = {
      active: 'bg-green-100 text-green-800 border-green-200',
      pending: 'bg-yellow-100 text-yellow-800 border-yellow-200',
      expired: 'bg-gray-100 text-gray-800 border-gray-200',
      cancelled: 'bg-red-100 text-red-800 border-red-200',
      processing: 'bg-blue-100 text-blue-800 border-blue-200',
      approved: 'bg-green-100 text-green-800 border-green-200',
      denied: 'bg-red-100 text-red-800 border-red-200',
      investigating: 'bg-yellow-100 text-yellow-800 border-yellow-200',
    };
    return styles[status.toLowerCase() as keyof typeof styles] || 'bg-gray-100 text-gray-800 border-gray-200';
  };

  const getStatusIcon = (status: string) => {
    const iconClass = "w-4 h-4";
    switch (status.toLowerCase()) {
      case 'approved':
        return <CheckCircle className={`${iconClass} text-green-600`} />;
      case 'denied':
        return <XCircle className={`${iconClass} text-red-600`} />;
      case 'investigating':
        return <Search className={`${iconClass} text-yellow-600`} />;
      case 'processing':
        return <Clock className={`${iconClass} text-blue-600`} />;
      case 'active':
        return <CheckCircle className={`${iconClass} text-green-600`} />;
      case 'pending':
        return <Clock className={`${iconClass} text-yellow-600`} />;
      case 'expired':
        return <XCircle className={`${iconClass} text-gray-600`} />;
      case 'cancelled':
        return <XCircle className={`${iconClass} text-red-600`} />;
      default:
        return <Clock className={`${iconClass} text-gray-600`} />;
    }
  };

  if (isLoading) {
    return <DashboardSkeleton />;
  }

  if (!customer) {
    return null; // Will redirect in useEffect
  }

  // Calculate stats
  const totalCoverage = policies.reduce((sum, p) => sum + p.coverage_amount, 0);
  const activePolicies = policies.filter(p => p.status === 'active').length;
  const claimsProcessed = claims.filter(c => c.status === 'approved').length;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Shield className="w-8 h-8 text-primary" />
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Frontier Insurance</h1>
                <p className="text-sm text-muted-foreground">Customer Portal</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <User className="w-5 h-5 text-muted-foreground" />
                <span className="text-sm font-medium">{customer.name}</span>
              </div>
              <Button variant="ghost" size="sm" onClick={handleLogout}>
                Logout
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Overview */}
        <StatsOverview 
          totalCoverage={totalCoverage}
          activePolicies={activePolicies}
          claimsProcessed={claimsProcessed}
        />

        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
          <Card className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => navigate('/apply')}>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle>Apply for Insurance</CardTitle>
                  <CardDescription>Get an instant quote</CardDescription>
                </div>
                <Plus className="w-8 h-8 text-primary" />
              </div>
            </CardHeader>
          </Card>

          <Card className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => navigate('/file-claim')}>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle>File a Claim</CardTitle>
                  <CardDescription>Report a loss or incident</CardDescription>
                </div>
                <AlertCircle className="w-8 h-8 text-orange-600" />
              </div>
            </CardHeader>
          </Card>
        </div>

        {/* Policies Section */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-2xl font-bold flex items-center gap-2">
              <Shield className="w-6 h-6" />
              My Policies
            </h2>
            <Button onClick={() => navigate('/apply')}>New Application</Button>
          </div>

          {policies.length === 0 ? (
            <EmptyState
              icon={<Shield className="w-12 h-12 text-gray-400" />}
              title="No Insurance Policies Yet"
              description="Start protecting what matters most. Get a personalized quote in minutes with our AI-powered insurance platform."
              action={{
                label: "Get Your First Quote",
                onClick: () => navigate('/apply')
              }}
            />
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {policies.map((policy) => (
                <Card key={policy.id} className="hover:shadow-lg transition-shadow cursor-pointer"
                      onClick={() => navigate(`/quote-result/${policy.id}`)}>
                  <CardHeader>
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <CardTitle className="text-lg">{policy.coverage_type} Insurance</CardTitle>
                        <CardDescription className="font-mono text-xs mt-1">
                          {policy.policy_number}
                        </CardDescription>
                      </div>
                      <div className="flex flex-col items-end gap-2">
                        <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border ${getStatusBadge(policy.status)}`}>
                          {getStatusIcon(policy.status)}
                          {policy.status.toUpperCase()}
                        </span>
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Coverage:</span>
                        <span className="font-medium">{formatCurrency(policy.coverage_amount)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Annual Premium:</span>
                        <span className="font-medium">{formatCurrency(policy.annual_premium)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Effective:</span>
                        <span className="font-medium">{formatDate(policy.effective_date)}</span>
                      </div>
                      {policy.expiration_date && (
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Expires:</span>
                          <span className="font-medium">{formatDate(policy.expiration_date)}</span>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>

        {/* Claims Section */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-2xl font-bold flex items-center gap-2">
              <FileText className="w-6 h-6" />
              My Claims
            </h2>
            <Button variant="outline" onClick={() => navigate('/file-claim')}>
              File New Claim
            </Button>
          </div>

          {claims.length === 0 ? (
            <EmptyState
              icon={<FileText className="w-12 h-12 text-gray-400" />}
              title="No Claims on Record"
              description="We're here to help when you need us. File a claim anytime for fast, AI-powered processing."
              action={{
                label: "File Your First Claim",
                onClick: () => navigate('/file-claim')
              }}
            />
          ) : (
            <div className="space-y-4">
              {claims.map((claim) => (
                <Card key={claim.id} className="hover:shadow-lg transition-shadow cursor-pointer"
                      onClick={() => navigate(`/claim-result/${claim.claim_number}`)}>
                  <CardHeader>
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex-1">
                        <CardTitle className="text-lg">Claim {claim.claim_number}</CardTitle>
                        <CardDescription className="mt-1">
                          Policy: {claim.policy_number}
                        </CardDescription>
                      </div>
                      <div className="flex flex-col items-end gap-2">
                        <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border ${getStatusBadge(claim.status)}`}>
                          {getStatusIcon(claim.status)}
                          {claim.status}
                        </span>
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-muted-foreground mb-3 line-clamp-2">
                      {claim.description}
                    </p>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                      <div>
                        <span className="text-muted-foreground block">Filed:</span>
                        <span className="font-medium">{formatDate(claim.created_at)}</span>
                      </div>
                      {claim.estimated_amount && (
                        <div>
                          <span className="text-muted-foreground block">Estimated:</span>
                          <span className="font-medium">{formatCurrency(claim.estimated_amount)}</span>
                        </div>
                      )}
                      {claim.settlement_amount && (
                        <div>
                          <span className="text-muted-foreground block">Settlement:</span>
                          <span className="font-medium">{claim.settlement_amount}</span>
                        </div>
                      )}
                      {claim.fraud_score !== undefined && (
                        <div>
                          <span className="text-muted-foreground block">Fraud Score:</span>
                          <span className={`font-medium ${
                            claim.fraud_score >= 80 ? 'text-red-600' : 
                            claim.fraud_score >= 60 ? 'text-yellow-600' : 
                            'text-green-600'
                          }`}>
                            {claim.fraud_score}/100
                          </span>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
