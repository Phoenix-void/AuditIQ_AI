type ButtonProps = {
  children: React.ReactNode;
  variant?: 'primary' | 'secondary';
} & React.ButtonHTMLAttributes<HTMLButtonElement>;

export function Button({ children, variant = 'primary', className = '', ...props }: ButtonProps) {
  const baseClasses = 'rounded-lg px-4 py-2 font-medium transition-colors';
  const variantClasses = variant === 'primary'
    ? 'bg-indigo-600 text-white hover:bg-indigo-700'
    : 'bg-slate-800 text-slate-100 hover:bg-slate-700';

  return (
    <button className={`${baseClasses} ${variantClasses} ${className}`.trim()} {...props}>
      {children}
    </button>
  );
}
