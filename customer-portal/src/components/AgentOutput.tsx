import { CheckCircle2, AlertTriangle, XCircle, TrendingUp, Shield, DollarSign, FileText } from 'lucide-react';

interface AgentOutputProps {
  agentName: string;
  outputData: any;
}

export function AgentOutput({ agentName, outputData }: AgentOutputProps) {
  if (!outputData) return null;

  // Helper to format currency values - avoid double $ signs
  const formatCurrency = (value: any): string => {
    if (value === null || value === undefined) return '';
    const strValue = String(value);
    // If already starts with $, return as-is
    if (strValue.startsWith('$')) return strValue;
    // If it's a number, format it
    if (typeof value === 'number') return `$${value.toLocaleString()}`;
    // Otherwise just add $ prefix
    return `$${strValue}`;
  };

  // Helper to render key-value pairs in a clean format
  const renderKeyValue = (key: string, value: any, icon?: React.ReactNode) => {
    if (value === null || value === undefined) return null;
    
    const displayValue = typeof value === 'object' ? JSON.stringify(value) : String(value);
    
    return (
      <div className="flex items-start gap-2 py-1" key={key}>
        {icon && <span className="mt-0.5">{icon}</span>}
        <div className="flex-1 min-w-0">
          <span className="text-xs font-medium text-gray-600 capitalize">
            {key.replace(/_/g, ' ')}:
          </span>
          <span className="ml-2 text-sm text-gray-900">{displayValue}</span>
        </div>
      </div>
    );
  };

  // Helper to get status badge
  const getStatusBadge = (status: string) => {
    const statusMap: Record<string, { icon: React.ReactNode; color: string; bg: string }> = {
      approved: { icon: <CheckCircle2 className="w-3 h-3" />, color: 'text-green-700', bg: 'bg-green-100' },
      denied: { icon: <XCircle className="w-3 h-3" />, color: 'text-red-700', bg: 'bg-red-100' },
      review: { icon: <AlertTriangle className="w-3 h-3" />, color: 'text-yellow-700', bg: 'bg-yellow-100' },
      investigating: { icon: <AlertTriangle className="w-3 h-3" />, color: 'text-orange-700', bg: 'bg-orange-100' },
      completed: { icon: <CheckCircle2 className="w-3 h-3" />, color: 'text-blue-700', bg: 'bg-blue-100' },
    };

    const config = statusMap[status.toLowerCase()] || { 
      icon: <FileText className="w-3 h-3" />, 
      color: 'text-gray-700', 
      bg: 'bg-gray-100' 
    };

    return (
      <span className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${config.bg} ${config.color}`}>
        {config.icon}
        <span className="capitalize">{status}</span>
      </span>
    );
  };

  // Format output based on agent type
  const formatOutput = () => {
    const agentType = agentName.toLowerCase();

    // Quote Agent - show pricing details
    if (agentType.includes('quote') || agentType.includes('pricing')) {
      // Support multiple premium field names
      const annualPremium = outputData.premium || outputData.annual_premium || outputData.final_annual_premium;
      const monthlyPremium = outputData.monthly_premium || outputData.final_monthly_premium;
      const basePremium = outputData.base_premium;
      
      return (
        <div className="space-y-2">
          {annualPremium && (
            <div className="flex items-center gap-2 p-2 bg-blue-50 rounded-lg">
              <DollarSign className="w-4 h-4 text-blue-600" />
              <div>
                <div className="text-xs text-gray-600">Annual Premium</div>
                <div className="text-lg font-bold text-blue-900">{formatCurrency(annualPremium)}</div>
              </div>
            </div>
          )}
          {monthlyPremium && renderKeyValue('monthly_premium', formatCurrency(monthlyPremium), <DollarSign className="w-3 h-3 text-blue-600" />)}
          {basePremium && renderKeyValue('base_premium', formatCurrency(basePremium), <DollarSign className="w-3 h-3 text-gray-600" />)}
          {outputData.coverage_amount && renderKeyValue('coverage_amount', formatCurrency(outputData.coverage_amount), <Shield className="w-3 h-3 text-blue-600" />)}
          {outputData.deductible && renderKeyValue('deductible', formatCurrency(outputData.deductible), <FileText className="w-3 h-3 text-gray-600" />)}
          {outputData.discounts_applied && Array.isArray(outputData.discounts_applied) && (
            <div className="mt-2">
              <div className="text-xs font-medium text-gray-600 mb-1">Discounts Applied:</div>
              <ul className="space-y-1">
                {outputData.discounts_applied.map((discount: string, idx: number) => (
                  <li key={idx} className="text-sm flex items-start gap-2">
                    <span className="text-green-500 mt-0.5">✓</span>
                    <span>{discount}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
          {outputData.total_discount_percentage && renderKeyValue('total_discount', `${outputData.total_discount_percentage}%`)}
          {outputData.price_competitiveness && renderKeyValue('price_competitiveness', outputData.price_competitiveness)}
          {outputData.decision && (
            <div className="mt-2">
              {getStatusBadge(outputData.decision)}
            </div>
          )}
          {outputData.reason && (
            <p className="text-sm text-gray-700 mt-2 p-2 bg-gray-50 rounded">{outputData.reason}</p>
          )}
        </div>
      );
    }

    // Fraud Detection Agent
    if (agentType.includes('fraud')) {
      return (
        <div className="space-y-2">
          {outputData.fraud_score !== undefined && (
            <div className="flex items-center gap-2 p-2 bg-orange-50 rounded-lg">
              <AlertTriangle className="w-4 h-4 text-orange-600" />
              <div className="flex-1">
                <div className="text-xs text-gray-600">Fraud Risk Score</div>
                <div className="flex items-center gap-2">
                  <div className="text-lg font-bold text-orange-900">{outputData.fraud_score}/100</div>
                  <div className="flex-1 bg-gray-200 rounded-full h-2">
                    <div 
                      className={`h-2 rounded-full ${outputData.fraud_score > 70 ? 'bg-red-500' : outputData.fraud_score > 40 ? 'bg-orange-500' : 'bg-green-500'}`}
                      style={{ width: `${outputData.fraud_score}%` }}
                    />
                  </div>
                </div>
              </div>
            </div>
          )}
          {outputData.risk_level && (
            <div className="mt-2">
              {getStatusBadge(outputData.risk_level)}
            </div>
          )}
          {outputData.flags && Array.isArray(outputData.flags) && outputData.flags.length > 0 && (
            <div className="mt-2">
              <div className="text-xs font-medium text-gray-600 mb-1">Risk Flags:</div>
              <ul className="space-y-1">
                {outputData.flags.map((flag: string, idx: number) => (
                  <li key={idx} className="text-sm flex items-start gap-2">
                    <span className="text-orange-500 mt-0.5">•</span>
                    <span>{flag}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      );
    }

    // Claims Adjuster / Settlement
    if (agentType.includes('adjuster') || agentType.includes('settlement')) {
      return (
        <div className="space-y-2">
          {outputData.settlement_amount && (
            <div className="flex items-center gap-2 p-2 bg-green-50 rounded-lg">
              <DollarSign className="w-4 h-4 text-green-600" />
              <div>
                <div className="text-xs text-gray-600">Settlement Amount</div>
                <div className="text-lg font-bold text-green-900">{outputData.settlement_amount}</div>
              </div>
            </div>
          )}
          {outputData.decision && (
            <div className="mt-2">
              {getStatusBadge(outputData.decision)}
            </div>
          )}
          {outputData.findings && (
            <div className="mt-2">
              <div className="text-xs font-medium text-gray-600 mb-1">Findings:</div>
              <p className="text-sm text-gray-700 p-2 bg-gray-50 rounded">{outputData.findings}</p>
            </div>
          )}
          {outputData.next_steps && (
            <div className="mt-2">
              <div className="text-xs font-medium text-gray-600 mb-1">Next Steps:</div>
              <p className="text-sm text-gray-700 p-2 bg-blue-50 rounded">{outputData.next_steps}</p>
            </div>
          )}
        </div>
      );
    }

    // Underwriting Agent
    if (agentType.includes('underwriting')) {
      return (
        <div className="space-y-2">
          {outputData.risk_score !== undefined && (
            <div className="flex items-center gap-2 p-2 bg-purple-50 rounded-lg">
              <TrendingUp className="w-4 h-4 text-purple-600" />
              <div className="flex-1">
                <div className="text-xs text-gray-600">Risk Assessment</div>
                <div className="flex items-center gap-2">
                  <div className="text-lg font-bold text-purple-900">{outputData.risk_score}/100</div>
                  <div className="flex-1 bg-gray-200 rounded-full h-2">
                    <div 
                      className={`h-2 rounded-full ${outputData.risk_score > 70 ? 'bg-red-500' : outputData.risk_score > 40 ? 'bg-yellow-500' : 'bg-green-500'}`}
                      style={{ width: `${outputData.risk_score}%` }}
                    />
                  </div>
                </div>
              </div>
            </div>
          )}
          {outputData.decision && (
            <div className="mt-2">
              {getStatusBadge(outputData.decision)}
            </div>
          )}
          {outputData.factors && Array.isArray(outputData.factors) && (
            <div className="mt-2">
              <div className="text-xs font-medium text-gray-600 mb-1">Risk Factors:</div>
              <ul className="space-y-1">
                {outputData.factors.map((factor: string, idx: number) => (
                  <li key={idx} className="text-sm flex items-start gap-2">
                    <span className="text-purple-500 mt-0.5">•</span>
                    <span>{factor}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      );
    }

    // Generic fallback - display key fields in a clean format
    const importantKeys = ['decision', 'status', 'amount', 'score', 'result', 'recommendation'];
    const otherKeys = Object.keys(outputData).filter(k => !importantKeys.includes(k));
    
    return (
      <div className="space-y-2">
        {/* Important fields first */}
        {importantKeys.map(key => {
          const value = outputData[key];
          if (value === undefined || value === null) return null;
          
          if (key === 'decision' || key === 'status') {
            return <div key={key} className="mt-2">{getStatusBadge(value)}</div>;
          }
          
          return renderKeyValue(key, value);
        })}
        
        {/* Other fields */}
        {otherKeys.map(key => renderKeyValue(key, outputData[key]))}
      </div>
    );
  };

  return (
    <div className="bg-gradient-to-br from-gray-50 to-gray-100 rounded-lg p-3 border border-gray-200">
      {formatOutput()}
    </div>
  );
}
