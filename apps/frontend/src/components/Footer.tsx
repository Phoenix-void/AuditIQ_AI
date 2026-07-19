export function Footer() {
  return (
    <footer className="border-t border-slate-800 bg-slate-950/80 px-6 py-10 text-sm text-slate-400">
      <div className="mx-auto flex max-w-6xl flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <p>© 2026 AuditIQ. AI business transformation for modern operators.</p>
        <div className="flex gap-4">
          <a href="/about" className="hover:text-slate-100">About</a>
          <a href="/login" className="hover:text-slate-100">Login</a>
        </div>
      </div>
    </footer>
  );
}
