import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { apiClient } from '@/services/api.service';
import { Loader2, AlertCircle, CheckCircle2 } from 'lucide-react';
import type { ClaimRequest } from '@/types/api.types';

export default function FileClaimPage() {
  const navigate = useNavigate();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [formData, setFormData] = useState({
    policyNumber: '',
    customerName: '',
    description: '',
    estimatedAmount: '',
    incidentDate: new Date().toISOString().split('T')[0],
  });

  // Load customer data from localStorage
  useEffect(() => {
    const storedCustomer = localStorage.getItem('currentCustomer');
    if (storedCustomer) {
      const customer = JSON.parse(storedCustomer);
      setFormData(prev => ({
        ...prev,
        customerName: customer.name || '',
      }));
    }
  }, []);

  const handleInputChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError(null);

    try {
      // Get customer from localStorage
      const storedCustomer = localStorage.getItem('currentCustomer');
      const customer = storedCustomer ? JSON.parse(storedCustomer) : null;

      const claimRequest: ClaimRequest = {
        description: `${formData.description}\n\nIncident Date: ${formData.incidentDate}`,
        policy_number: formData.policyNumber || undefined,
        customer_name: formData.customerName || undefined,
        customer_id: customer?.email || undefined,
        estimated_amount: formData.estimatedAmount
          ? parseFloat(formData.estimatedAmount)
          : undefined,
      };

      const response = await apiClient.submitClaim(claimRequest);
      setWorkflowId(response.workflow_id);

      // Navigate to results page after a short delay
      setTimeout(() => {
        navigate(`/claim-result/${response.workflow_id}`);
      }, 2000);
    } catch (err: any) {
      setError(err.response?.data?.message || err.message || 'Failed to submit claim');
      setIsSubmitting(false);
    }
  };

  if (workflowId) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-amber-50 to-orange-100 p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <CheckCircle2 className="w-16 h-16 text-green-500 mx-auto mb-4" />
            <CardTitle>Claim Submitted!</CardTitle>
            <CardDescription>
              Your claim is being processed by our AI agents
            </CardDescription>
          </CardHeader>
          <CardContent className="text-center space-y-4">
            <div className="flex items-center justify-center gap-2">
              <Loader2 className="h-5 w-5 animate-spin text-primary" />
              <p className="text-sm text-muted-foreground">
                Processing claim {workflowId}...
              </p>
            </div>
            <p className="text-sm">You will be redirected to your claim status shortly</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 to-orange-100 py-12 px-4">
      <div className="max-w-3xl mx-auto">
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-2 mb-4">
            <AlertCircle className="w-10 h-10 text-orange-600" />
            <h1 className="text-4xl font-bold text-gray-900">File a Claim</h1>
          </div>
          <p className="text-xl text-gray-600">First Notice of Loss (FNOL)</p>
          <p className="text-sm text-muted-foreground mt-2">
            Our AI agents will process your claim quickly and efficiently
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Claim Information</CardTitle>
            <CardDescription>
              Provide details about your loss or incident
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-6">
              <div className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="policyNumber">Policy Number</Label>
                    <Input
                      id="policyNumber"
                      name="policyNumber"
                      value={formData.policyNumber}
                      onChange={handleInputChange}
                      placeholder="POL-2024-00001"
                    />
                    <p className="text-xs text-muted-foreground">
                      Leave blank if you don't know
                    </p>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="customerName">Your Name</Label>
                    <Input
                      id="customerName"
                      name="customerName"
                      value={formData.customerName}
                      onChange={handleInputChange}
                      placeholder="John Doe"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="incidentDate">Date of Incident *</Label>
                    <Input
                      id="incidentDate"
                      name="incidentDate"
                      type="date"
                      value={formData.incidentDate}
                      onChange={handleInputChange}
                      max={new Date().toISOString().split('T')[0]}
                      required
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="estimatedAmount">Estimated Loss Amount</Label>
                    <Input
                      id="estimatedAmount"
                      name="estimatedAmount"
                      type="number"
                      value={formData.estimatedAmount}
                      onChange={handleInputChange}
                      placeholder="5000"
                      min="0"
                      step="0.01"
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="description">Description of Loss/Incident *</Label>
                  <Textarea
                    id="description"
                    name="description"
                    value={formData.description}
                    onChange={handleInputChange}
                    placeholder="Please provide a detailed description of what happened, including location, circumstances, and any damage or injuries..."
                    rows={8}
                    required
                  />
                  <p className="text-xs text-muted-foreground">
                    Include as much detail as possible to help us process your claim
                  </p>
                </div>
              </div>

              {error && (
                <div className="bg-destructive/10 text-destructive px-4 py-3 rounded-md">
                  {error}
                </div>
              )}

              <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
                <h4 className="font-semibold text-sm mb-2">What happens next?</h4>
                <ul className="text-sm space-y-1 text-muted-foreground">
                  <li>✓ AI Claims Intake Agent will validate your claim</li>
                  <li>✓ Fraud Detection Agent will screen for risk indicators</li>
                  <li>✓ Claims Adjuster Agent will review and settle</li>
                  <li>✓ Billing Agent will process approved payments</li>
                </ul>
              </div>

              <div className="flex gap-4">
                <Button type="submit" className="flex-1" disabled={isSubmitting}>
                  {isSubmitting ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Submitting Claim...
                    </>
                  ) : (
                    'Submit Claim'
                  )}
                </Button>
                <Button type="button" variant="outline" onClick={() => navigate('/dashboard')}>
                  Cancel
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
