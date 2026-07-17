import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { toast } from "sonner";
import { Lock, Loader2 } from "lucide-react";
import Logo from "../components/Logo";
import { login, publicConfig } from "../lib/api";

export default function LoginPage() {
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [circular, setCircular] = useState("");
  const nav = useNavigate();

  useEffect(() => {
    publicConfig().then((c) => setCircular(c.circular || "")).catch(() => {});
  }, []);

  const submit = async (e) => {
    e.preventDefault();
    if (!password) return;
    setLoading(true);
    try {
      const { token, role } = await login(password);
      localStorage.setItem("atelier_token", token);
      localStorage.setItem("atelier_role", role);
      toast.success(`Welcome — ${role.replace("_", " ")}`);
      nav(role === "admin" ? "/admin" : "/teacher");
    } catch (err) {
      toast.error("Invalid password. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen paper-texture flex items-center justify-center px-4">
      <div className="w-full max-w-5xl grid lg:grid-cols-5 gap-10 items-center">
        {/* Left: Hero */}
        <div className="lg:col-span-3 space-y-8 animate-fade-up">
          <Logo size="lg" />
          <div className="max-w-xl">
            <div className="text-[10px] tracking-[0.35em] text-atelier-red font-medium mb-3 uppercase">
              Reggio-inspired daily planner
            </div>
            <h1 className="font-serif text-5xl md:text-6xl leading-[1.05] text-atelier-ink">
              A warm studio for
              <span className="block italic text-atelier-red"> preschool teaching.</span>
            </h1>
            <p className="mt-6 text-atelier-muted font-sans text-base md:text-lg leading-relaxed">
              Daily time-blocked plans, monthly themes, provocations, rhymes and stories —
              curated for Pre-Nursery, Nursery, K1 and K2.
            </p>
          </div>

          {circular && (
            <div data-testid="login-circular" className="max-w-xl bg-white border border-atelier-border rounded-2xl p-5 shadow-warm">
              <div className="text-[10px] tracking-[0.35em] text-atelier-red uppercase mb-2">Circular</div>
              <div className="text-sm text-atelier-ink leading-relaxed">{circular}</div>
            </div>
          )}
        </div>

        {/* Right: Login card */}
        <div className="lg:col-span-2">
          <form
            onSubmit={submit}
            className="bg-white rounded-2xl border border-atelier-border p-8 shadow-warm animate-fade-up"
          >
            <div className="text-[10px] tracking-[0.35em] text-atelier-muted uppercase mb-2">Sign in</div>
            <h2 className="font-serif text-3xl text-atelier-ink mb-6">Enter your password</h2>

            <div className="relative">
              <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-atelier-muted" strokeWidth={1.5} />
              <Input
                data-testid="login-password-input"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Class or admin password"
                className="pl-10 h-12 rounded-xl bg-atelier-cream border-atelier-border focus-visible:ring-atelier-red"
                autoFocus
              />
            </div>

            <Button
              data-testid="login-submit-button"
              type="submit"
              disabled={loading}
              className="w-full mt-5 h-12 rounded-full bg-atelier-red hover:bg-atelier-red-dark text-white font-medium tracking-wide transition-colors active:scale-[0.98]"
            >
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : "Enter Studio"}
            </Button>

            <div className="mt-6 text-[11px] text-atelier-muted leading-relaxed">
              Separate passwords are issued for each class and for the administrator.
              Contact the Atelier admin if you have lost yours.
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
