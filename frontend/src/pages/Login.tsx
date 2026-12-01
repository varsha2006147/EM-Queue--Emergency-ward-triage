import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Activity, Eye, EyeOff, Loader2 } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import { useSimulatorStore } from '../hooks/useSimulatorStore';

export default function Login() {
  const navigate = useNavigate();
  const { setCurrentUser } = useSimulatorStore();

  const [staffId, setStaffId] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [forgotMsg, setForgotMsg] = useState(false);

  const [errors, setErrors] = useState<{ staffId?: string; password?: string }>({});

  const validate = () => {
    const newErrors: { staffId?: string; password?: string } = {};
    if (!staffId.trim()) {
      newErrors.staffId = 'Staff ID or Email is required';
    }
    if (!password) {
      newErrors.password = 'Password is required';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setForgotMsg(false);

    if (!validate()) return;

    setIsSubmitting(true);

    // Simulate 600ms auth check
    setTimeout(() => {
      // Derive a display name from input or default to Dr. Demo
      const nameInput = staffId.includes('@') ? staffId.split('@')[0] : staffId;
      const formattedName =
        nameInput.trim() ? `Dr. ${nameInput.charAt(0).toUpperCase() + nameInput.slice(1)}` : 'Dr. Demo';

      setCurrentUser({
        name: formattedName,
        email: staffId.includes('@') ? staffId : `${staffId}@hospital.org`,
      });

      setIsSubmitting(false);
      navigate('/');
    }, 600);
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-4 bg-gradient-to-br from-slate-50 to-white dark:from-slate-950 dark:to-slate-900 selection:bg-[#0F6E56] selection:text-white">
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        className="w-full max-w-sm flex flex-col items-center"
      >
        {/* Brand Header */}
        <div className="flex items-center space-x-3 mb-6">
          <div className="h-10 w-10 rounded-xl bg-[#0F6E56] flex items-center justify-center text-white shadow-sm">
            <Activity className="h-6 w-6" />
          </div>
          <span className="text-2xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">
            EM-Queue
          </span>
        </div>

        {/* Login Card */}
        <Card className="w-full">
          <CardHeader className="text-center pb-4">
            <CardTitle className="text-xl font-bold">Sign in to EM-Queue</CardTitle>
            <CardDescription className="text-xs text-slate-500 dark:text-slate-400">
              Emergency ward triage and operations
            </CardDescription>
          </CardHeader>

          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4" noValidate>
              {/* Email / Staff ID */}
              <div>
                <label
                  htmlFor="staffId"
                  className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5"
                >
                  Staff ID or Email
                </label>
                <Input
                  id="staffId"
                  type="text"
                  placeholder="e.g. dr.jenkins@hospital.org"
                  value={staffId}
                  onChange={(e) => {
                    setStaffId(e.target.value);
                    if (errors.staffId) setErrors((prev) => ({ ...prev, staffId: undefined }));
                  }}
                  disabled={isSubmitting}
                  className={errors.staffId ? 'border-red-500 focus-visible:ring-red-500' : ''}
                />
                {errors.staffId && (
                  <p className="text-xs text-red-500 mt-1 font-medium">{errors.staffId}</p>
                )}
              </div>

              {/* Password */}
              <div>
                <label
                  htmlFor="password"
                  className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5"
                >
                  Password
                </label>
                <div className="relative">
                  <Input
                    id="password"
                    type={showPassword ? 'text' : 'password'}
                    placeholder="••••••••"
                    value={password}
                    onChange={(e) => {
                      setPassword(e.target.value);
                      if (errors.password) setErrors((prev) => ({ ...prev, password: undefined }));
                    }}
                    disabled={isSubmitting}
                    className={`pr-10 ${errors.password ? 'border-red-500 focus-visible:ring-red-500' : ''}`}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    tabIndex={-1}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-300 transition"
                  >
                    {showPassword ? (
                      <EyeOff className="h-4 w-4" />
                    ) : (
                      <Eye className="h-4 w-4" />
                    )}
                  </button>
                </div>
                {errors.password && (
                  <p className="text-xs text-red-500 mt-1 font-medium">{errors.password}</p>
                )}
              </div>

              {/* Submit Button */}
              <Button
                type="submit"
                disabled={isSubmitting}
                className="w-full bg-[#0F6E56] hover:bg-[#0A5542] text-white font-medium shadow-sm transition mt-2 h-10"
              >
                {isSubmitting ? (
                  <span className="flex items-center space-x-2">
                    <Loader2 className="h-4 w-4 animate-spin" />
                    <span>Signing in...</span>
                  </span>
                ) : (
                  'Sign in'
                )}
              </Button>

              {/* Forgot password link */}
              <div className="text-center pt-1">
                <button
                  type="button"
                  onClick={() => setForgotMsg(!forgotMsg)}
                  className="text-xs text-slate-500 hover:text-[#0F6E56] dark:hover:text-teal-400 transition underline underline-offset-2"
                >
                  Forgot password?
                </button>
                {forgotMsg && (
                  <p className="text-xs text-slate-600 dark:text-slate-400 mt-2 bg-slate-100 dark:bg-slate-800 p-2 rounded-lg">
                    Please contact your hospital IT department or system administrator to reset credentials.
                  </p>
                )}
              </div>
            </form>
          </CardContent>
        </Card>

        {/* Footer Subtext */}
        <p className="text-xs text-slate-400 dark:text-slate-500 mt-6 font-medium">
          For authorized hospital staff only
        </p>
      </motion.div>
    </div>
  );
}
