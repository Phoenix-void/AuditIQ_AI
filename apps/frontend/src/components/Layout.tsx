import { Link, NavLink } from 'react-router-dom';
import { GuidedTour } from './GuidedTour';

const links = [
  { to: '/', label: 'Home' },
  { to: '/about', label: 'About' },
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/workspaces', label: 'Workspaces' },
  { to: '/billing', label: 'Billing' },
];

export function Layout({ children }: { children: React.ReactNode }) {
  return (
    <div style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #020617 0%, #111827 100%)', color: '#f8fafc' }}>
      <header style={{ borderBottom: '1px solid rgba(148, 163, 184, 0.2)', background: 'rgba(3, 7, 18, 0.8)', backdropFilter: 'blur(12px)' }}>
        <div style={{ maxWidth: '1120px', margin: '0 auto', padding: '1rem 1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Link to="/" style={{ fontSize: '1.25rem', fontWeight: 700, letterSpacing: '0.04em' }}>AUDITIQ</Link>
          <nav style={{ display: 'flex', gap: '1rem' }}>
            {links.map((link) => (
              <NavLink key={link.to} to={link.to} style={({ isActive }) => ({ color: isActive ? '#818cf8' : '#cbd5e1', fontWeight: 500 })}>
                {link.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>
      <div>{children}</div>
      <GuidedTour />
    </div>
  );
}
