import { useEffect, useState } from "react";
import { useNavigate, useSearchParams, Link } from "react-router-dom";
import { toast } from "react-toastify";
import { useAuth } from "../context/AuthContext";

export default function CustomerLogin() {
  const { requestOtp, verifyOtp, table, setTable } = useAuth();
  const nav = useNavigate();
  const [params] = useSearchParams();

  const [step, setStep] = useState(1);       // 1 = phone, 2 = otp
  const [phone, setPhone] = useState("");
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [busy, setBusy] = useState(false);
  const [devCode, setDevCode] = useState(null);

  // capture table from ?table= (QR deep link) once
  useEffect(() => {
    const t = params.get("table");
    if (t) setTable(t);
  }, [params, setTable]);

  async function sendCode(e) {
    e.preventDefault();
    setBusy(true);
    try {
      const data = await requestOtp(phone);
      setDevCode(data.debug_code || null);   // shown only in dev/console mode
      setStep(2);
      toast.success("OTP sent to " + phone);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Could not send OTP");
    } finally { setBusy(false); }
  }

  async function verify(e) {
    e.preventDefault();
    setBusy(true);
    try {
      await verifyOtp(phone, code, table, name);
      toast.success("Verified! Welcome 🎉");
      nav(table ? "/menu" : "/dashboard");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Verification failed");
    } finally { setBusy(false); }
  }

  return (
    <div className="max-w-md mx-auto">
      {table && (
        <div className="glass px-5 py-4 mb-4 text-center">
          <div className="text-slate-400 text-sm">You're seated at</div>
          <div className="text-3xl font-bold text-amber-400">Table {table}</div>
        </div>
      )}
      <div className="glass p-8">
        <h2 className="text-2xl font-bold mb-1">
          {step === 1 ? "Login to order" : "Enter OTP"}
        </h2>
        <p className="text-slate-400 text-sm mb-5">
          {step === 1
            ? "We'll text you a one-time code to verify your number."
            : `Code sent to ${phone}`}
        </p>

        {step === 1 ? (
          <form onSubmit={sendCode} className="grid gap-3">
            <input className="input" placeholder="Your name (optional)"
                   value={name} onChange={(e) => setName(e.target.value)} />
            <input className="input" placeholder="Phone e.g. +9198XXXXXXXX"
                   value={phone} onChange={(e) => setPhone(e.target.value)} required />
            <button className="btn btn-primary" disabled={busy}>
              {busy ? "Sending…" : "Send OTP"}
            </button>
          </form>
        ) : (
          <form onSubmit={verify} className="grid gap-3">
            {devCode && (
              <div className="text-xs text-amber-300 bg-amber-500/10 rounded-lg px-3 py-2">
                Dev mode — your code is <b>{devCode}</b>
              </div>
            )}
            <input className="input tracking-[0.4em] text-center text-lg"
                   placeholder="______" maxLength={6} value={code}
                   onChange={(e) => setCode(e.target.value.replace(/\D/g, ""))} required />
            <button className="btn btn-primary" disabled={busy}>
              {busy ? "Verifying…" : "Verify & Continue"}
            </button>
            <button type="button" className="btn btn-ghost" onClick={() => setStep(1)}>
              Change number
            </button>
          </form>
        )}

        <div className="mt-5 text-center text-sm text-slate-400">
          <Link to="/menu" className="text-amber-400">Just browsing? View the menu →</Link>
        </div>
      </div>
      <p className="text-center text-xs text-slate-500 mt-4">
        Staff member? <Link to="/staff/login" className="text-slate-300 underline">Staff login</Link>
      </p>
    </div>
  );
}
