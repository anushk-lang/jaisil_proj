import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../App';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { toast } from 'sonner';
import { Lightbulb, ArrowRight } from 'lucide-react';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [isRegister, setIsRegister] = useState(false);
  const [loading, setLoading] = useState(false);
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      if (isRegister) {
        await register(email, password, name);
        toast.success('Account created successfully');
      } else {
        await login(email, password);
        toast.success('Welcome back!');
      }
      navigate('/admin');
    } catch (err) {
      toast.error(err.message || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex">
      {/* Left Brand Panel */}
      <div className="hidden lg:flex lg:w-1/2 bg-[hsl(var(--sidebar))] relative items-center justify-center overflow-hidden">
        <div
          className="absolute inset-0 opacity-[0.08]"
          style={{
            backgroundImage: 'url(https://images.unsplash.com/photo-1698717239744-314cf99c5e12?crop=entropy&cs=srgb&fm=jpg&ixlib=rb-4.1.0&q=85&w=1920)',
            backgroundSize: 'cover',
            backgroundPosition: 'center',
            filter: 'grayscale(100%)'
          }}
        />
        <div className="relative z-10 text-center px-12">
          <div className="w-20 h-20 rounded-2xl bg-[hsl(var(--sidebar-active))] flex items-center justify-center mx-auto mb-8">
            <Lightbulb className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-4xl text-white mb-4 font-display tracking-tight">
            <span style={{fontWeight: 300}}>LUMI</span><span style={{fontWeight: 700}}>BRIGHT</span>
          </h1>
          <p className="text-[hsl(var(--sidebar-muted-foreground))] text-lg leading-relaxed max-w-md">
            Premium LED Lighting Solutions<br />
            Content Management System
          </p>
          <div className="mt-12 flex items-center gap-4 justify-center text-[hsl(var(--sidebar-muted-foreground))] text-sm">
            <span>15+ Brands</span>
            <span className="w-1 h-1 rounded-full bg-[hsl(var(--sidebar-muted-foreground))]" />
            <span>3000+ Products</span>
            <span className="w-1 h-1 rounded-full bg-[hsl(var(--sidebar-muted-foreground))]" />
            <span>AI Powered</span>
          </div>
        </div>
      </div>

      {/* Right Login Form */}
      <div className="flex-1 flex items-center justify-center p-6 bg-background">
        <Card className="w-full max-w-md border-border shadow-lg">
          <CardHeader className="space-y-2 pb-4">
            <div className="lg:hidden flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-xl bg-[hsl(var(--primary))] flex items-center justify-center">
                <Lightbulb className="w-5 h-5 text-white" />
              </div>
              <div>
                <h2 className="font-display text-lg">
                  <span style={{fontWeight: 300}}>LUMI</span><span style={{fontWeight: 700}}>BRIGHT</span>
                </h2>
                <p className="text-[10px] text-muted-foreground tracking-wider">ADMIN CMS</p>
              </div>
            </div>
            <CardTitle className="text-2xl font-display">{isRegister ? 'Create Account' : 'Welcome Back'}</CardTitle>
            <CardDescription>
              {isRegister ? 'Set up your admin account' : 'Sign in to manage your product catalog'}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              {isRegister && (
                <div className="space-y-2">
                  <Label htmlFor="name">Full Name</Label>
                  <Input
                    id="name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Enter your name"
                    required={isRegister}
                    data-testid="login-name-input"
                  />
                </div>
              )}
              <div className="space-y-2">
                <Label htmlFor="email">Email</Label>
                <Input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="admin@lumibright.co.uk"
                  required
                  data-testid="login-email-input"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="password">Password</Label>
                <Input
                  id="password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  required
                  data-testid="login-password-input"
                />
              </div>
              <Button type="submit" className="w-full" disabled={loading} data-testid="login-submit-button">
                {loading ? (
                  <span className="flex items-center gap-2">
                    <span className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin" />
                    {isRegister ? 'Creating...' : 'Signing in...'}
                  </span>
                ) : (
                  <span className="flex items-center gap-2">
                    {isRegister ? 'Create Account' : 'Sign In'}
                    <ArrowRight className="w-4 h-4" />
                  </span>
                )}
              </Button>
              <button
                type="button"
                onClick={() => setIsRegister(!isRegister)}
                className="w-full text-center text-sm text-muted-foreground hover:text-foreground transition-colors pt-2"
              >
                {isRegister ? 'Already have an account? Sign in' : "Don't have an account? Register"}
              </button>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
