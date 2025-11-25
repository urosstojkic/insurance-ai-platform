import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { apiClient } from '@/services/api.service';
import { Shield, Loader2 } from 'lucide-react';
import type { QuoteRequest } from '@/types/api.types';
import { ProgressBar } from '@/components/ProgressBar';
import { ProcessingAnimation } from '@/components/ProcessingAnimation';
import { fireSuccessConfetti } from '@/lib/confetti';

export default function InsuranceApplication() {
  const navigate = useNavigate();
  const [currentStep, setCurrentStep] = useState(1);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const formSteps = ['Personal Info', 'Coverage Details', 'Risk Assessment', 'Review'];

  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    age: '',
    address: '',
    occupation: '',
    creditScore: '',
    maritalStatus: 'single',
    priorClaimsCount: '0',
    yearsClaimFree: '5',
    coverageType: 'Auto' as 'Auto' | 'Home' | 'Life' | 'Health',
    coverageAmount: '100000',
  });

  // Load customer data from localStorage
  useEffect(() => {
    const storedCustomer = localStorage.getItem('currentCustomer');
    if (storedCustomer) {
      const customer = JSON.parse(storedCustomer);
      setFormData(prev => ({
        ...prev,
        name: customer.name || '',
        email: customer.email || '',
        phone: customer.phone || '',
        age: customer.age?.toString() || '',
        address: customer.address || '',
        occupation: customer.occupation || '',
        creditScore: customer.creditScore?.toString() || '',
        maritalStatus: customer.maritalStatus || 'single',
      }));
    }
  }, []);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  // Update progress based on form completion
  useEffect(() => {
    const { name, email, phone, age, coverageType, coverageAmount } = formData;
    
    if (!name || !email || !phone || !age) {
      setCurrentStep(1);
    } else if (!coverageType || !coverageAmount) {
      setCurrentStep(2);
    } else if (!formData.occupation) {
      setCurrentStep(3);
    } else {
      setCurrentStep(4);
    }
  }, [formData]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError(null);

    try {
      const quoteRequest: QuoteRequest = {
        customer_info: {
          name: formData.name,
          age: parseInt(formData.age),
          email: formData.email,
          phone: formData.phone,
          address: formData.address,
          occupation: formData.occupation || undefined,
          creditScore: formData.creditScore ? parseInt(formData.creditScore) : undefined,
          maritalStatus: formData.maritalStatus || undefined,
          priorClaimsCount: parseInt(formData.priorClaimsCount),
          yearsClaimFree: parseInt(formData.yearsClaimFree),
        },
        coverage_type: formData.coverageType,
        coverage_amount: parseInt(formData.coverageAmount),
      };

      const response = await apiClient.generateQuote(quoteRequest);
      setWorkflowId(response.workflow_id);
      
      // Fire confetti on success
      fireSuccessConfetti();
      
      // Navigate to results page after a short delay
      setTimeout(() => {
        navigate(`/quote-result/${response.workflow_id}`);
      }, 2000);
    } catch (err: any) {
      setError(err.response?.data?.message || err.message || 'Failed to generate quote');
      setIsSubmitting(false);
    }
  };

  if (workflowId) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 p-4">
        <Card className="w-full max-w-md">
          <CardContent className="pt-6">
            <ProcessingAnimation message="Generating your personalized quote..." />
            <p className="text-center text-sm text-muted-foreground mt-4">
              Our AI agents are analyzing your information
            </p>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4">
      <div className="max-w-3xl mx-auto">
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-2 mb-4">
            <Shield className="w-10 h-10 text-primary" />
            <h1 className="text-4xl font-bold text-gray-900">Frontier Insurance</h1>
          </div>
          <p className="text-xl text-gray-600">Apply for Insurance Coverage</p>
          <p className="text-sm text-muted-foreground mt-2">
            Powered by AI Agents for instant quotes and approvals
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Insurance Application</CardTitle>
            <CardDescription>
              Fill out the form below to get an instant quote from our AI-powered platform
            </CardDescription>
          </CardHeader>
          <CardContent>
            {/* Progress Bar */}
            <ProgressBar 
              currentStep={currentStep} 
              totalSteps={formSteps.length} 
              steps={formSteps}
            />
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Personal Information */}
              <div className="space-y-4">
                <h3 className="text-lg font-semibold">Personal Information</h3>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="name">Full Name *</Label>
                    <Input
                      id="name"
                      name="name"
                      value={formData.name}
                      onChange={handleInputChange}
                      placeholder="John Doe"
                      required
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="age">Age *</Label>
                    <Input
                      id="age"
                      name="age"
                      type="number"
                      value={formData.age}
                      onChange={handleInputChange}
                      placeholder="30"
                      min="18"
                      max="100"
                      required
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="email">Email *</Label>
                    <Input
                      id="email"
                      name="email"
                      type="email"
                      value={formData.email}
                      onChange={handleInputChange}
                      placeholder="john@example.com"
                      required
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="phone">Phone *</Label>
                    <Input
                      id="phone"
                      name="phone"
                      type="tel"
                      value={formData.phone}
                      onChange={handleInputChange}
                      placeholder="(555) 123-4567"
                      required
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="address">Address *</Label>
                  <Input
                    id="address"
                    name="address"
                    value={formData.address}
                    onChange={handleInputChange}
                    placeholder="123 Main St, City, State 12345"
                    required
                  />
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="occupation">Occupation</Label>
                    <Input
                      id="occupation"
                      name="occupation"
                      value={formData.occupation}
                      onChange={handleInputChange}
                      placeholder="Software Engineer"
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="maritalStatus">Marital Status</Label>
                    <select
                      id="maritalStatus"
                      name="maritalStatus"
                      value={formData.maritalStatus}
                      onChange={handleInputChange}
                      className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                    >
                      <option value="single">Single</option>
                      <option value="married">Married</option>
                      <option value="divorced">Divorced</option>
                      <option value="widowed">Widowed</option>
                    </select>
                  </div>
                </div>
              </div>

              {/* Coverage Information */}
              <div className="space-y-4">
                <h3 className="text-lg font-semibold">Coverage Details</h3>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="coverageType">Coverage Type *</Label>
                    <select
                      id="coverageType"
                      name="coverageType"
                      value={formData.coverageType}
                      onChange={handleInputChange}
                      className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                      required
                    >
                      <option value="Auto">Auto Insurance</option>
                      <option value="Home">Home Insurance</option>
                      <option value="Life">Life Insurance</option>
                      <option value="Health">Health Insurance</option>
                    </select>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="coverageAmount">Coverage Amount *</Label>
                    <select
                      id="coverageAmount"
                      name="coverageAmount"
                      value={formData.coverageAmount}
                      onChange={handleInputChange}
                      className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                      required
                    >
                      <option value="50000">$50,000</option>
                      <option value="100000">$100,000</option>
                      <option value="250000">$250,000</option>
                      <option value="500000">$500,000</option>
                      <option value="1000000">$1,000,000</option>
                    </select>
                  </div>
                </div>
              </div>

              {/* Risk Information */}
              <div className="space-y-4">
                <h3 className="text-lg font-semibold">Additional Information</h3>
                
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="creditScore">Credit Score</Label>
                    <Input
                      id="creditScore"
                      name="creditScore"
                      type="number"
                      value={formData.creditScore}
                      onChange={handleInputChange}
                      placeholder="750"
                      min="300"
                      max="850"
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="priorClaimsCount">Prior Claims</Label>
                    <Input
                      id="priorClaimsCount"
                      name="priorClaimsCount"
                      type="number"
                      value={formData.priorClaimsCount}
                      onChange={handleInputChange}
                      min="0"
                      max="10"
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="yearsClaimFree">Years Claim-Free</Label>
                    <Input
                      id="yearsClaimFree"
                      name="yearsClaimFree"
                      type="number"
                      value={formData.yearsClaimFree}
                      onChange={handleInputChange}
                      min="0"
                      max="50"
                    />
                  </div>
                </div>
              </div>

              {error && (
                <div className="bg-destructive/10 text-destructive px-4 py-3 rounded-md">
                  {error}
                </div>
              )}

              <div className="flex gap-4">
                <Button
                  type="submit"
                  className="flex-1"
                  disabled={isSubmitting}
                >
                  {isSubmitting ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Processing...
                    </>
                  ) : (
                    'Get Instant Quote'
                  )}
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => navigate('/dashboard')}
                >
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
