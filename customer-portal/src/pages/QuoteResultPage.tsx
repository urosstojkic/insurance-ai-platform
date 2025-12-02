import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { apiClient } from '@/services/api.service';
import { Loader2, CheckCircle2, XCircle, AlertTriangle, ArrowRight, Home, Info } from 'lucide-react';
import type { WorkflowExecution, WorkflowStep } from '@/types/api.types';
// import { formatDateTime } from '@/lib/utils';
import { AgentOutput } from '@/components/AgentOutput';
import { AgentWorkingBadge } from '@/components/ProcessingAnimation';

export default function QuoteResultPage() {
  const { workflowId } = useParams<{ workflowId: string }>();
  const navigate = useNavigate();
  const [workflow, setWorkflow] = useState<WorkflowExecution | null>(null);
  const [steps, setSteps] = useState<WorkflowStep[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [additionalInfo, setAdditionalInfo] = useState<Record<string, any>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (workflowId) {
      loadWorkflowDetails();
      const interval = setInterval(loadWorkflowDetails, 3000);
      return () => clearInterval(interval);
    }
  }, [workflowId]);

  const loadWorkflowDetails = async () => {
    if (!workflowId) return;

    try {
      const [workflowData, stepsData] = await Promise.all([
        apiClient.getWorkflow(workflowId),
        apiClient.getWorkflowSteps(workflowId),
      ]);
      
      setWorkflow(workflowData);
      setSteps(stepsData);
      setIsLoading(false);
    } catch (err: any) {
      console.error('Error loading workflow:', err);
      setError(err.message);
      setIsLoading(false);
    }
  };

  const handleProvideAdditionalInfo = async () => {
    if (!workflowId) return;

    setIsSubmitting(true);
    try {
      const response = await apiClient.provideAdditionalQuoteInfo(workflowId, additionalInfo);
      
      // Reload workflow to see updated status
      await loadWorkflowDetails();
      setAdditionalInfo({});
    } catch (err: any) {
      console.error('Error submitting additional info:', err);
      alert(err.response?.data?.detail || err.message || 'Failed to submit additional information');
    } finally {
      setIsSubmitting(false);
    }
  };

  const getStepIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle2 className="w-5 h-5 text-green-600" />;
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-600" />;
      case 'running':
        return <Loader2 className="w-5 h-5 text-blue-600 animate-spin" />;
      default:
        return <div className="w-5 h-5 border-2 border-gray-300 rounded-full" />;
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100">
        <Card className="w-full max-w-md">
          <CardContent className="py-12 text-center">
            <Loader2 className="w-12 h-12 animate-spin text-primary mx-auto mb-4" />
            <p className="text-muted-foreground">Loading quote details...</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (error || !workflow) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <AlertTriangle className="w-16 h-16 text-yellow-600 mx-auto mb-4" />
            <CardTitle>Unable to Load Quote</CardTitle>
            <CardDescription>{error || 'Quote not found'}</CardDescription>
          </CardHeader>
          <CardContent className="text-center">
            <Button onClick={() => navigate('/dashboard')}>Return to Dashboard</Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  const quote = workflow.output_data?.quote;
  const underwriting = workflow.output_data?.underwriting;
  const status = workflow.output_data?.status;
  const isPendingInfo = status === 'pending_additional_info';
  // const decision = workflow.output_data?.decision;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4">
      <div className="max-w-4xl mx-auto space-y-6">
        {/* Header */}
        <div className="text-center">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">Insurance Quote Result</h1>
          <p className="text-muted-foreground">Workflow ID: {workflowId}</p>
        </div>

        {/* Quote Summary */}
        {quote && (
          <Card>
            <CardHeader>
              <div className="flex items-start justify-between">
                <div>
                  <CardTitle className="text-2xl">Your Quote</CardTitle>
                  <CardDescription>Generated for {quote.customer_name}</CardDescription>
                </div>
                <div className={`px-4 py-2 rounded-full text-sm font-medium ${
                  quote.risk_classification === 'Preferred' ? 'bg-green-100 text-green-800' :
                  quote.risk_classification === 'Standard' ? 'bg-blue-100 text-blue-800' :
                  quote.risk_classification === 'Substandard' ? 'bg-yellow-100 text-yellow-800' :
                  'bg-red-100 text-red-800'
                }`}>
                  {quote.risk_classification}
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h3 className="font-semibold mb-3">Coverage Details</h3>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Coverage Type:</span>
                      <span className="font-medium">{quote.coverage_type}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Coverage Amount:</span>
                      <span className="font-medium">{quote.coverage_amount}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Quote Expires:</span>
                      <span className="font-medium">{quote.quote_expiration_date}</span>
                    </div>
                  </div>
                </div>

                <div>
                  <h3 className="font-semibold mb-3">Premium</h3>
                  <div className="bg-primary/10 rounded-lg p-4 space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-muted-foreground">Annual:</span>
                      <span className="text-2xl font-bold text-primary">{quote.annual_premium}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-muted-foreground">Monthly:</span>
                      <span className="text-lg font-semibold">{quote.monthly_premium}</span>
                    </div>
                  </div>
                </div>
              </div>

              {quote.coverage_details && quote.coverage_details.length > 0 && (
                <div>
                  <h3 className="font-semibold mb-2">What's Covered</h3>
                  <ul className="space-y-1">
                    {quote.coverage_details.map((detail: string, idx: number) => (
                      <li key={idx} className="text-sm flex items-start gap-2">
                        <CheckCircle2 className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                        <span>{detail}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {quote.exclusions && quote.exclusions.length > 0 && (
                <div>
                  <h3 className="font-semibold mb-2">Exclusions</h3>
                  <ul className="space-y-1">
                    {quote.exclusions.map((exclusion: string, idx: number) => (
                      <li key={idx} className="text-sm flex items-start gap-2 text-muted-foreground">
                        <XCircle className="w-4 h-4 text-red-600 mt-0.5 flex-shrink-0" />
                        <span>{exclusion}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <p className="text-sm font-medium mb-2">Next Steps:</p>
                <p className="text-sm text-muted-foreground">{quote.next_steps}</p>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Additional Information Required - MOVED TO TOP */}
        {isPendingInfo && underwriting && (
          <Card className="border-yellow-400 bg-yellow-50 shadow-lg mb-6">
            <CardHeader>
              <div className="flex items-start gap-3">
                <Info className="w-6 h-6 text-yellow-600 flex-shrink-0 mt-1" />
                <div className="flex-1">
                  <CardTitle className="text-yellow-900 text-xl">⚠️ Action Required</CardTitle>
                  <CardDescription className="text-yellow-800 mt-1 font-medium">
                    Please provide additional information to complete your quote
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              {underwriting.rationale && (
                <div className="bg-white rounded-lg p-4 border border-yellow-300 shadow-sm">
                  <p className="text-sm font-medium text-gray-900 mb-1">Why we need this:</p>
                  <p className="text-sm text-gray-700">{underwriting.rationale}</p>
                </div>
              )}

              <div className="bg-white rounded-lg p-4 border border-yellow-200 space-y-4">
                <h3 className="font-semibold text-gray-900 flex items-center gap-2">
                  <span className="text-red-500">*</span>
                  Required Information
                </h3>
                {underwriting.required_fields?.map((field: string) => (
                  <div key={field} className="space-y-2">
                    <Label htmlFor={field} className="text-gray-900 font-medium">
                      {field.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                      <span className="text-red-500 ml-1">*</span>
                    </Label>
                    {underwriting.field_descriptions?.[field] && (
                      <p className="text-xs text-gray-600 bg-gray-50 p-2 rounded border border-gray-200">
                        💡 {underwriting.field_descriptions[field]}
                      </p>
                    )}
                    <Input
                      id={field}
                      type={field.includes('score') ? 'number' : 'text'}
                      placeholder={`Enter ${field.replace(/_/g, ' ')}`}
                      value={additionalInfo[field] || ''}
                      onChange={(e) => setAdditionalInfo({
                        ...additionalInfo,
                        [field]: field.includes('score') ? parseInt(e.target.value) || 0 : e.target.value
                      })}
                      className="bg-white border-gray-300"
                      required
                    />
                  </div>
                ))}
              </div>

              <div className="flex gap-3">
                <Button 
                  onClick={handleProvideAdditionalInfo}
                  disabled={isSubmitting || !underwriting.required_fields?.every(f => additionalInfo[f])}
                  className="flex-1 bg-yellow-600 hover:bg-yellow-700"
                  size="lg"
                >
                  {isSubmitting ? (
                    <>
                      <Loader2 className="mr-2 w-4 h-4 animate-spin" />
                      Submitting...
                    </>
                  ) : (
                    <>
                      <ArrowRight className="mr-2 w-4 h-4" />
                      Submit & Continue
                    </>
                  )}
                </Button>
                <Button 
                  variant="outline"
                  onClick={() => navigate('/dashboard')}
                  disabled={isSubmitting}
                  size="lg"
                >
                  Save for Later
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Workflow Steps */}
        <Card>
          <CardHeader>
            <CardTitle>Processing Timeline</CardTitle>
            <CardDescription>AI agents working on your quote</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {steps.map((step, idx) => (
                <div key={step.step_number} className="flex gap-4">
                  <div className="flex flex-col items-center">
                    {getStepIcon(step.status)}
                    {idx < steps.length - 1 && (
                      <div className="w-0.5 h-12 bg-gray-200 my-2" />
                    )}
                  </div>
                  <div className="flex-1 pb-4">
                    <div className="flex items-center justify-between mb-1">
                      <div className="flex items-center gap-2">
                        <h4 className="font-semibold">{step.agent_name}</h4>
                        {step.status === 'running' && <AgentWorkingBadge agentName="" />}
                      </div>
                      <span className="text-xs text-muted-foreground">
                        {step.duration_ms}ms
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground mb-2">{step.input_summary}</p>
                    {step.output_data && (
                      <AgentOutput agentName={step.agent_name} outputData={step.output_data} />
                    )}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Actions */}
        <div className="flex gap-4 justify-center">
          <Button size="lg" onClick={() => navigate('/dashboard')}>
            <Home className="mr-2 w-4 h-4" />
            Back to Dashboard
          </Button>
          {quote && quote.risk_classification !== 'Declined' && (
            <Button size="lg" variant="outline">
              <ArrowRight className="mr-2 w-4 h-4" />
              Proceed with Application
            </Button>
          )}
        </div>
      </div>
    </div>
  );
}
