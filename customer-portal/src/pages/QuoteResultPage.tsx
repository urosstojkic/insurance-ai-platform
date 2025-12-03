import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { apiClient } from '@/services/api.service';
import { Loader2, CheckCircle2, XCircle, AlertTriangle, ArrowRight, Home } from 'lucide-react';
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
  const isDeclined = underwriting?.decision === 'DECLINE' || quote?.risk_classification === 'Declined';
  const isRefer = underwriting?.decision === 'REFER';
  const status = workflow.output_data?.status;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4">
      <div className="max-w-4xl mx-auto space-y-6">
        {/* Header */}
        <div className="text-center">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">Insurance Quote Result</h1>
          <p className="text-muted-foreground">Workflow ID: {workflowId}</p>
        </div>

        {/* Declined Banner */}
        {isDeclined && (
          <Card className="border-red-300 bg-red-50">
            <CardContent className="py-6">
              <div className="flex items-start gap-4">
                <div className="flex-shrink-0">
                  <div className="w-12 h-12 rounded-full bg-red-100 flex items-center justify-center">
                    <XCircle className="w-7 h-7 text-red-600" />
                  </div>
                </div>
                <div className="flex-1">
                  <h3 className="text-xl font-bold text-red-900 mb-2">Quote Application Declined</h3>
                  <p className="text-red-800 mb-3">
                    Unfortunately, we are unable to offer you insurance coverage at this time.
                  </p>
                  {underwriting?.rationale && (
                    <div className="bg-white/50 rounded-lg p-3 mb-3">
                      <p className="text-sm font-medium text-red-900 mb-1">Reason:</p>
                      <p className="text-sm text-red-800">{underwriting.rationale}</p>
                    </div>
                  )}
                  {underwriting?.risk_factors && underwriting.risk_factors.length > 0 && (
                    <div className="bg-white/50 rounded-lg p-3">
                      <p className="text-sm font-medium text-red-900 mb-2">Risk Factors Identified:</p>
                      <ul className="list-disc list-inside space-y-1">
                        {underwriting.risk_factors.map((factor: string, idx: number) => (
                          <li key={idx} className="text-sm text-red-800">{factor}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* REFER Decision Banner */}
        {!isDeclined && isRefer && (
          <Card className="border-yellow-400 bg-yellow-50">
            <CardContent className="py-6">
              <div className="flex items-start gap-4">
                <div className="flex-shrink-0">
                  <div className="w-12 h-12 rounded-full bg-yellow-100 flex items-center justify-center">
                    <AlertTriangle className="w-7 h-7 text-yellow-600" />
                  </div>
                </div>
                <div className="flex-1">
                  <h3 className="text-xl font-bold text-yellow-900 mb-2">Application Under Review</h3>
                  <p className="text-yellow-800 mb-3">
                    Your quote requires additional review before we can provide final approval. Your policy will not start until this review is complete.
                  </p>
                  
                  {underwriting?.rationale && (
                    <div className="bg-white/60 rounded-lg p-3 mb-3">
                      <p className="text-sm font-medium text-yellow-900 mb-1">Review Reason:</p>
                      <p className="text-sm text-yellow-800">{underwriting.rationale}</p>
                    </div>
                  )}

                  {underwriting?.conditions && underwriting.conditions.length > 0 && (
                    <div className="bg-white/60 rounded-lg p-3 mb-3">
                      <p className="text-sm font-medium text-yellow-900 mb-2">Required Information:</p>
                      <ul className="list-disc list-inside space-y-1">
                        {underwriting.conditions.map((condition: string, idx: number) => (
                          <li key={idx} className="text-sm text-yellow-800">{condition}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Fallback: show recommended_action if conditions is empty */}
                  {(!underwriting?.conditions || underwriting.conditions.length === 0) && underwriting?.recommended_action && (
                    <div className="bg-white/60 rounded-lg p-3 mb-3">
                      <p className="text-sm font-medium text-yellow-900 mb-1">Next Steps:</p>
                      <p className="text-sm text-yellow-800">{underwriting.recommended_action}</p>
                    </div>
                  )}

                  <div className="bg-white/60 rounded-lg p-4 mt-3">
                    <p className="text-sm font-medium text-yellow-900 mb-2">⏱️ What Happens Next:</p>
                    <ul className="space-y-2 text-sm text-yellow-800">
                      <li className="flex items-start gap-2">
                        <span className="font-medium min-w-fit">1.</span>
                        <span>Our underwriting team will review your application within <strong>2-3 business days</strong></span>
                      </li>
                      <li className="flex items-start gap-2">
                        <span className="font-medium min-w-fit">2.</span>
                        <span>You may be contacted to provide additional documentation or information</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <span className="font-medium min-w-fit">3.</span>
                        <span>You'll receive an email notification once the review is complete</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <span className="font-medium min-w-fit">4.</span>
                        <span>If approved, your policy will be issued and coverage will begin</span>
                      </li>
                    </ul>
                    
                    <div className="mt-4 pt-3 border-t border-yellow-300">
                      <p className="text-sm font-medium text-yellow-900">Need to provide information?</p>
                      <p className="text-sm text-yellow-800 mt-1">
                        Contact our underwriting team at <a href="mailto:underwriting@frontier-insurance.com" className="underline font-medium">underwriting@frontier-insurance.com</a> or call <span className="font-medium">1-800-FRONTIER</span>
                      </p>
                      <p className="text-xs text-yellow-700 mt-2">Reference your application ID: <span className="font-mono font-medium">{workflowId}</span></p>
                    </div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Status-based Alert Banner */}
        {!isDeclined && !isRefer && status === 'declined_underwriting' && (
          <Card className="border-red-300 bg-red-50">
            <CardContent className="py-6">
              <div className="flex items-center gap-3">
                <XCircle className="w-8 h-8 text-red-600" />
                <div>
                  <h3 className="text-lg font-bold text-red-900">Application Declined</h3>
                  <p className="text-sm text-red-800">Your quote application did not meet our underwriting criteria.</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Estimated Quote for REFER */}
        {quote && !isDeclined && isRefer && (
          <Card className="border-yellow-200">
            <CardHeader>
              <div className="flex items-start gap-3">
                <AlertTriangle className="w-6 h-6 text-yellow-600 mt-1" />
                <div className="flex-1">
                  <CardTitle className="text-2xl">Estimated Quote (Pending Review)</CardTitle>
                  <CardDescription>
                    This quote is preliminary and subject to change based on underwriting review
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-yellow-900">Estimated Annual Premium:</span>
                  <span className="text-xl font-bold text-yellow-900">{quote.annual_premium}</span>
                </div>
                <p className="text-xs text-yellow-700">
                  ⚠️ <strong>Important:</strong> This premium is an estimate only. Your final premium may differ based on the underwriting review and any additional information provided.
                </p>
              </div>
              
              <div className="text-sm text-muted-foreground space-y-1">
                <div className="flex justify-between">
                  <span>Coverage Type:</span>
                  <span className="font-medium">{quote.coverage_type}</span>
                </div>
                <div className="flex justify-between">
                  <span>Coverage Amount:</span>
                  <span className="font-medium">{quote.coverage_amount}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Quote Summary */}
        {quote && !isDeclined && !isRefer && (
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
          {!isDeclined && !isRefer && quote && (
            <Button size="lg" variant="default">
              <ArrowRight className="mr-2 w-4 h-4" />
              Proceed with Application
            </Button>
          )}
          {isRefer && (
            <Button size="lg" variant="outline" className="border-yellow-400 text-yellow-700 hover:bg-yellow-50" disabled>
              <AlertTriangle className="mr-2 w-4 h-4" />
              Awaiting Review
            </Button>
          )}
        </div>
      </div>
    </div>
  );
}
