import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ShieldHalf, ArrowRight } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { register, loading, error } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ full_name: "", email: "", password: "", team: "SOC Team" });

  const handleSubmit = async (e) => {
    e.preventDefault();
    const ok = await register(form);
    if (ok) navigate("/");
  };

  return (
    <div className="min-h-screen bg-base-900 bg-grid flex items-center justify-center px-4">
      <div className="w-full max-w-sm">
        <div className="flex flex-col items-center mb-8">
          <div className="w-12 h-12 rounded-lg bg-signal/10 border border-signal/30 flex items-center justify-center mb-3">
            <ShieldHalf className="text-signal" size={22} />
          </div>
          <h1 className="font-mono text-lg font-semibold tracking-wide">Create analyst account</h1>
          <p className="text-ink-500 text-sm mt-1">Join the SOC monitoring team</p>
        </div>

        <form onSubmit={handleSubmit} className="bg-base-800/60 border border-base-700 rounded-xl p-6 space-y-4">
          <div>
            <label className="block text-xs font-mono uppercase tracking-wide text-ink-500 mb-1.5">Full name</label>
            <input
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              required
              className="w-full bg-base-900 border border-base-600 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:border-signal/50 focus:ring-1 focus:ring-signal/30"
            />
          </div>
          <div>
            <label className="block text-xs font-mono uppercase tracking-wide text-ink-500 mb-1.5">Email</label>
            <input
              type="email"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              required
              className="w-full bg-base-900 border border-base-600 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:border-signal/50 focus:ring-1 focus:ring-signal/30"
            />
          </div>
          <div>
            <label className="block text-xs font-mono uppercase tracking-wide text-ink-500 mb-1.5">Password</label>
            <input
              type="password"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              required
              minLength={6}
              className="w-full bg-base-900 border border-base-600 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:border-signal/50 focus:ring-1 focus:ring-signal/30"
            />
          </div>
          <div>
            <label className="block text-xs font-mono uppercase tracking-wide text-ink-500 mb-1.5">Team</label>
            <input
              value={form.team}
              onChange={(e) => setForm({ ...form, team: e.target.value })}
              className="w-full bg-base-900 border border-base-600 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:border-signal/50 focus:ring-1 focus:ring-signal/30"
            />
          </div>

          {error && <p className="text-alert-critical text-xs">{error}</p>}

          <button
            type="submit"
            disabled={loading}
            className="w-full flex items-center justify-center gap-2 bg-signal text-base-950 font-medium text-sm rounded-lg py-2.5 hover:opacity-90 transition-opacity disabled:opacity-50"
          >
            {loading ? "Creating account…" : "Create account"}
            {!loading && <ArrowRight size={15} />}
          </button>
        </form>

        <p className="text-center text-sm text-ink-500 mt-5">
          Already have an account?{" "}
          <Link to="/login" className="text-signal hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
