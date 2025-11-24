import { Loader2 } from 'lucide-react';

interface ProcessingAnimationProps {
  message?: string;
}

export function ProcessingAnimation({ message = "AI agents are processing your request..." }: ProcessingAnimationProps) {
  return (
    <div className="flex flex-col items-center justify-center py-12">
      <div className="relative">
        {/* Outer pulsing ring */}
        <div className="absolute inset-0 rounded-full bg-primary opacity-20 animate-ping" />
        
        {/* Middle pulsing ring */}
        <div className="absolute inset-2 rounded-full bg-primary opacity-30 animate-pulse" />
        
        {/* Inner spinner */}
        <div className="relative p-6 bg-primary bg-opacity-10 rounded-full">
          <Loader2 className="w-12 h-12 text-primary animate-spin" />
        </div>
      </div>
      
      <div className="mt-6 text-center">
        <p className="text-lg font-medium text-gray-900 mb-2">{message}</p>
        <div className="flex items-center justify-center gap-1">
          <span className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
          <span className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
          <span className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
        </div>
      </div>
    </div>
  );
}

interface AgentWorkingBadgeProps {
  agentName: string;
}

export function AgentWorkingBadge({ agentName }: AgentWorkingBadgeProps) {
  return (
    <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-50 border border-blue-200">
      <div className="flex items-center gap-1">
        <span className="w-1.5 h-1.5 bg-blue-600 rounded-full animate-pulse" />
        <span className="w-1.5 h-1.5 bg-blue-600 rounded-full animate-pulse" style={{ animationDelay: '200ms' }} />
        <span className="w-1.5 h-1.5 bg-blue-600 rounded-full animate-pulse" style={{ animationDelay: '400ms' }} />
      </div>
      <span className="text-sm font-medium text-blue-900">{agentName} working...</span>
    </div>
  );
}
