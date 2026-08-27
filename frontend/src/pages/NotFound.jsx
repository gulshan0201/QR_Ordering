import { Link } from "react-router-dom";
export default function NotFound() {
  return (
    <div className="glass p-12 text-center">
      <h1 className="text-3xl font-bold text-amber-400">404</h1>
      <p className="text-slate-300 mt-2">Page not found.</p>
      <Link to="/" className="btn btn-primary mt-4 inline-block">Go Home</Link>
    </div>
  );
}
