import { Navigate } from 'react-router-dom';

interface DemoGuardProps {
  children: React.ReactNode;
}

/**
 * Route guard that checks if user has entered the demo password.
 * Redirects to the demo gate page if not authenticated.
 */
export function DemoGuard({ children }: DemoGuardProps) {
  const hasAccess = sessionStorage.getItem('demoAccess') === 'granted';
  
  if (!hasAccess) {
    return <Navigate to="/" replace />;
  }
  
  return <>{children}</>;
}
