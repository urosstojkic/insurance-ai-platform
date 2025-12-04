import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Shield, Lock, AlertCircle } from 'lucide-react';

const DEMO_PASSWORD = 'Zava4FSI';

export default function DemoGatePage() {
  const navigate = useNavigate();
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError(null);

    // Small delay for UX
    setTimeout(() => {
      if (password === DEMO_PASSWORD) {
        // Store demo access in sessionStorage
        sessionStorage.setItem('demoAccess', 'granted');
        navigate('/register');
      } else {
        setError('Invalid access code');
        setIsSubmitting(false);
      }
    }, 300);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-white/10 backdrop-blur-sm rounded-2xl mb-4">
            <Shield className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-white mb-1">Frontier Insurance</h1>
          <p className="text-blue-200 text-sm">Demo Portal</p>
        </div>

        {/* Password Form */}
        <div className="bg-white/10 backdrop-blur-md rounded-2xl p-8 border border-white/20">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="text-center mb-6">
              <Lock className="w-10 h-10 text-blue-300 mx-auto mb-3" />
              <p className="text-white/80 text-sm">
                Enter access code to continue
              </p>
            </div>

            <div className="space-y-2">
              <Input
                type="password"
                placeholder="Access code"
                value={password}
                onChange={(e) => {
                  setPassword(e.target.value);
                  setError(null);
                }}
                disabled={isSubmitting}
                className="bg-white/10 border-white/20 text-white placeholder:text-white/50 text-center text-lg tracking-widest"
                autoFocus
              />
            </div>

            {error && (
              <div className="flex items-center justify-center gap-2 text-red-300 text-sm">
                <AlertCircle className="w-4 h-4" />
                <span>{error}</span>
              </div>
            )}

            <Button
              type="submit"
              disabled={isSubmitting || !password}
              className="w-full bg-white text-slate-900 hover:bg-blue-50"
            >
              {isSubmitting ? 'Verifying...' : 'Enter'}
            </Button>
          </form>
        </div>

        {/* Footer */}
        <p className="text-center text-white/40 text-xs mt-6">
          Microsoft AI Stack Demo
        </p>
      </div>
    </div>
  );
}
