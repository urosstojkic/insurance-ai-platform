import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { TrendingUp, Shield, CheckCircle2, LucideIcon } from 'lucide-react';
import { AnimatedCounter } from './AnimatedCounter';

interface StatCardProps {
  title: string;
  value: number;
  prefix?: string;
  suffix?: string;
  icon: LucideIcon;
  iconColor: string;
  iconBgColor: string;
  trend?: {
    value: number;
    label: string;
  };
}

export function StatCard({ 
  title, 
  value, 
  prefix = '', 
  suffix = '', 
  icon: Icon, 
  iconColor,
  iconBgColor,
  trend 
}: StatCardProps) {
  return (
    <Card className="overflow-hidden">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm font-medium text-muted-foreground">
            {title}
          </CardTitle>
          <div className={`p-2 rounded-lg ${iconBgColor}`}>
            <Icon className={`w-5 h-5 ${iconColor}`} />
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="space-y-2">
          <div className="text-3xl font-bold">
            <AnimatedCounter value={value} prefix={prefix} suffix={suffix} />
          </div>
          {trend && (
            <div className="flex items-center gap-1 text-sm">
              <TrendingUp className="w-4 h-4 text-green-600" />
              <span className="text-green-600 font-medium">+{trend.value}%</span>
              <span className="text-muted-foreground">{trend.label}</span>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

interface StatsOverviewProps {
  totalCoverage: number;
  activePolicies: number;
  claimsProcessed: number;
}

export function StatsOverview({ totalCoverage, activePolicies, claimsProcessed }: StatsOverviewProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
      <StatCard
        title="Total Coverage"
        value={totalCoverage}
        prefix="$"
        icon={Shield}
        iconColor="text-blue-600"
        iconBgColor="bg-blue-100"
        trend={{ value: 12, label: "from last year" }}
      />
      <StatCard
        title="Active Policies"
        value={activePolicies}
        icon={CheckCircle2}
        iconColor="text-green-600"
        iconBgColor="bg-green-100"
      />
      <StatCard
        title="Claims Processed"
        value={claimsProcessed}
        icon={CheckCircle2}
        iconColor="text-purple-600"
        iconBgColor="bg-purple-100"
      />
    </div>
  );
}
