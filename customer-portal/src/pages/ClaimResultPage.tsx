import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { apiClient } from '@/services/api.service';
import { Loader2, CheckCircle2, XCircle, AlertTriangle, Home } from 'lucide-react';
import type { WorkflowExecution, WorkflowStep, Claim } from '@/types/api.types';
// import { formatDateTime } from '@/lib/utils';
import { AgentOutput } from '@/components/AgentOutput';

export default function ClaimResultPage() {
  const { workflowId } = useParams<{ workflowId: string }>();
  const navigate = useNavigate();
  const [workflow, setWorkflow] = useState<WorkflowExecution | null>(null);
  const [steps, setSteps] = useState<WorkflowStep[]>([]);
  const [claim, setClaim] = useState<Claim | null>(null);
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

      // Try to load claim details
      try {
        const claimData = await apiClient.getClaim(workflowId);
        setClaim(claimData);
      } catch (err) {
        console.warn('Could not load claim details:', err);
      }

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
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-amber-50 to-orange-100">
        <Card className="w-full max-w-md">
          <CardContent className="py-12 text-center">
            <Loader2 className="w-12 h-12 animate-spin text-primary mx-auto mb-4" />
            <p className="text-muted-foreground">Loading claim details...</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (error || !workflow) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-amber-50 to-orange-100 p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <AlertTriangle className="w-16 h-16 text-yellow-600 mx-auto mb-4" />
            <CardTitle>Unable to Load Claim</CardTitle>
            <CardDescription>{error || 'Claim not found'}</CardDescription>
          </CardHeader>
          <CardContent className="text-center">
            <Button onClick={() => navigate('/dashboard')}>Return to Dashboard</Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  const result = workflow.output_data || {};
  const decision = result.decision || result.settlement?.decision;
  const isDenied = decision === 'DENY' || decision === 'DENIED';
  const isInvestigate = decision === 'INVESTIGATE';
  const denialReason = result.settlement?.denial_reason || result.denial_reason;

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 to-orange-100 py-12 px-4">
      <div className="max-w-4xl mx-auto space-y-6">
        {/* Header */}
        <div className="text-center">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">Claim Status</h1>
          <p className="text-muted-foreground">Claim Number: {workflowId}</p>
        </div>

        {/* Denied Banner */}
        {isDenied && (
          <Card className="border-red-300 bg-red-50">
            <CardContent className="py-6">
              <div className="flex items-start gap-4">
                <div className="flex-shrink-0">
                  <div className="w-12 h-12 rounded-full bg-red-100 flex items-center justify-center">
                    <XCircle className="w-7 h-7 text-red-600" />
                  </div>
                </div>
                <div className="flex-1">
                  <h3 className="text-xl font-bold text-red-900 mb-2">Claim Denied</h3>
                  <p className="text-red-800 mb-3">
                    We regret to inform you that your claim has been denied and will not be paid.
                  </p>
                  {denialReason && (
                    <div className="bg-white/50 rounded-lg p-3 mb-3">
                      <p className="text-sm font-medium text-red-900 mb-1">Reason for Denial:</p>
                      <p className="text-sm text-red-800">{denialReason}</p>
                    </div>
                  )}
                  {result.fraud_score > 50 && (
                    <div className="bg-white/50 rounded-lg p-3">
                      <p className="text-sm font-medium text-red-900 mb-1">Additional Information:</p>
                      <p className="text-sm text-red-800">
                        This claim was flagged during our fraud detection review process (Risk Score: {result.fraud_score}/100).
                      </p>
                    </div>
                  )}
                  <div className="mt-4 text-sm text-red-800">
                    <p className="font-medium">What you can do:</p>
                    <ul className="list-disc list-inside mt-2 space-y-1">
                      <li>Review the denial reason carefully</li>
                      <li>Contact our claims department if you have questions</li>
                      <li>You may appeal this decision within 30 days</li>
                    </ul>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Investigation Banner */}
        {!isDenied && isInvestigate && (
          <Card className="border-yellow-400 bg-yellow-50">
            <CardContent className="py-6">
              <div className="flex items-start gap-4">
                <div className="flex-shrink-0">
                  <div className="w-12 h-12 rounded-full bg-yellow-100 flex items-center justify-center">
                    <AlertTriangle className="w-7 h-7 text-yellow-600" />
                  </div>
                </div>
                <div className="flex-1">
                  <h3 className="text-xl font-bold text-yellow-900 mb-2">Claim Under Investigation</h3>
                  <p className="text-yellow-800 mb-3">
                    Your claim requires additional investigation before we can make a settlement decision. Payment is on hold until the investigation is complete.
                  </p>
                  
                  {result.settlement?.reason && (
                    <div className="bg-white/60 rounded-lg p-3 mb-3">
                      <p className="text-sm font-medium text-yellow-900 mb-1">Investigation Reason:</p>
                      <p className="text-sm text-yellow-800">{result.settlement.reason}</p>
                    </div>
                  )}

                  {result.fraud_score && result.fraud_score >= 60 && (
                    <div className="bg-white/60 rounded-lg p-3 mb-3">
                      <p className="text-sm font-medium text-yellow-900 mb-1">Fraud Risk Assessment:</p>
                      <p className="text-sm text-yellow-800">
                        Our fraud detection system flagged this claim for review (Risk Score: {result.fraud_score}/100). This is a routine precautionary measure to protect all policyholders.
                      </p>
                    </div>
                  )}

                  <div className="bg-white/60 rounded-lg p-4 mt-3">
                    <p className="text-sm font-medium text-yellow-900 mb-2">🔍 Investigation Process:</p>
                    <ul className="space-y-2 text-sm text-yellow-800">
                      <li className="flex items-start gap-2">
                        <span className="font-medium min-w-fit">1.</span>
                        <span>A claims investigator will be assigned within <strong>1 business day</strong></span>
                      </li>
                      <li className="flex items-start gap-2">
                        <span className="font-medium min-w-fit">2.</span>
                        <span>Investigation typically takes <strong>5-10 business days</strong> depending on complexity</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <span className="font-medium min-w-fit">3.</span>
                        <span>You may be contacted for additional documentation, photos, or statements</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <span className="font-medium min-w-fit">4.</span>
                        <span>We may conduct site visits, interviews, or third-party verifications</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <span className="font-medium min-w-fit">5.</span>
                        <span>You'll receive a final decision via email once the investigation concludes</span>
                      </li>
                    </ul>
                    
                    <div className="mt-4 pt-3 border-t border-yellow-300">
                      <p className="text-sm font-medium text-yellow-900">Questions about your investigation?</p>
                      <p className="text-sm text-yellow-800 mt-1">
                        Contact our claims investigation team at <a href="mailto:investigations@frontier-insurance.com" className="underline font-medium">investigations@frontier-insurance.com</a> or call <span className="font-medium">1-800-CLAIMS-1</span>
                      </p>
                      <p className="text-xs text-yellow-700 mt-2">Reference your claim number: <span className="font-mono font-medium">{workflowId}</span></p>
                    </div>

                    <div className="mt-3 pt-3 border-t border-yellow-300">
                      <p className="text-xs text-yellow-700">
                        <strong>Your Rights:</strong> You have the right to request status updates, provide additional evidence, and appeal the final decision if you disagree with the outcome.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Claim Summary */}
        <Card>
          <CardHeader>
            <div className="flex items-start justify-between">
              <div>
                <CardTitle className="text-2xl">Claim Details</CardTitle>
                <CardDescription>
                  {claim?.customer_name && `Filed by ${claim.customer_name}`}
                </CardDescription>
              </div>
              <div className={`px-4 py-2 rounded-full text-sm font-medium ${
                decision === 'APPROVE' ? 'bg-green-100 text-green-800' :
                decision === 'DENY' ? 'bg-red-100 text-red-800' :
                decision === 'INVESTIGATE' ? 'bg-yellow-100 text-yellow-800' :
                'bg-blue-100 text-blue-800'
              }`}>
                {decision || 'Processing'}
              </div>
            </div>
          </CardHeader>
          <CardContent className="space-y-6">
            {claim && (
              <>
                <div>
                  <h3 className="font-semibold mb-2">Description</h3>
                  <p className="text-sm text-muted-foreground">{claim.description}</p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <h4 className="text-sm font-semibold mb-1">Policy Number</h4>
                    <p className="text-sm text-muted-foreground font-mono">{claim.policy_number}</p>
                  </div>
                  {claim.estimated_amount && (
                    <div>
                      <h4 className="text-sm font-semibold mb-1">Estimated Amount</h4>
                      <p className="text-sm text-muted-foreground">${claim.estimated_amount}</p>
                    </div>
                  )}
                  {claim.settlement_amount && (
                    <div>
                      <h4 className="text-sm font-semibold mb-1">Settlement Amount</h4>
                      <p className="text-lg font-bold text-green-600">{claim.settlement_amount}</p>
                    </div>
                  )}
                </div>
              </>
            )}

            {result.settlement_amount && (
              <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-2">
                  <CheckCircle2 className="w-5 h-5 text-green-600" />
                  <h3 className="font-semibold">Claim Approved</h3>
                </div>
                <p className="text-sm text-muted-foreground mb-3">
                  Your claim has been approved for settlement
                </p>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span>Settlement Amount:</span>
                    <span className="font-bold text-green-600 text-lg">{result.settlement_amount}</span>
                  </div>
                  {result.intake?.severity && (
                    <div className="flex justify-between">
                      <span>Severity:</span>
                      <span className="font-medium">{result.intake.severity}</span>
                    </div>
                  )}
                  {result.fraud_score !== undefined && (
                    <div className="flex justify-between">
                      <span>Fraud Risk Score:</span>
                      <span className="font-medium">{result.fraud_score}/100</span>
                    </div>
                  )}
                </div>
              </div>
            )}

            {decision === 'INVESTIGATE' && (
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-2">
                  <AlertTriangle className="w-5 h-5 text-yellow-600" />
                  <h3 className="font-semibold text-yellow-800">Additional Investigation Required</h3>
                </div>
                <p className="text-sm text-muted-foreground">
                  Your claim requires further investigation. We'll contact you within 2-3 business days.
                </p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Workflow Steps */}
        <Card>
          <CardHeader>
            <CardTitle>Processing Timeline</CardTitle>
            <CardDescription>AI agents working on your claim</CardDescription>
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
                      <h4 className="font-semibold">{step.agent_name}</h4>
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
        </div>
      </div>
    </div>
  );
}
