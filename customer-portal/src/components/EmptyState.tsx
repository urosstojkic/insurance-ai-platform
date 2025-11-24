import { FileQuestion, AlertCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';

interface EmptyStateProps {
  icon?: React.ReactNode;
  title: string;
  description: string;
  action?: {
    label: string;
    onClick: () => void;
  };
}

export function EmptyState({ icon, title, description, action }: EmptyStateProps) {
  return (
    <Card>
      <CardContent className="py-16">
        <div className="text-center max-w-md mx-auto">
          <div className="mb-4 flex justify-center">
            <div className="p-4 bg-gray-100 rounded-full">
              {icon || <FileQuestion className="w-12 h-12 text-gray-400" />}
            </div>
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">{title}</h3>
          <p className="text-muted-foreground mb-6">{description}</p>
          {action && (
            <Button onClick={action.onClick} size="lg">
              {action.label}
            </Button>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
