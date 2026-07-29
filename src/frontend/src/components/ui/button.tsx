import { forwardRef, type ButtonHTMLAttributes } from 'react';

type ButtonVariant =
  | 'primary'
  | 'secondary'
  | 'accent'
  | 'ghost'
  | 'destructive';
type ButtonSize = 'sm' | 'md' | 'lg';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
}

const variantStyles: Record<ButtonVariant, string> = {
  primary:
    'bg-tinta text-ink-inverse hover:bg-tinta-light focus-visible:ring-tinta disabled:bg-tinta/50',
  secondary:
    'border border-border bg-white text-ink-primary hover:bg-parchment-muted focus-visible:ring-tinta',
  accent:
    'bg-ochre text-ink-inverse hover:bg-ochre-light focus-visible:ring-ochre disabled:bg-ochre/50',
  ghost:
    'text-ink-secondary hover:bg-parchment-muted hover:text-ink-primary focus-visible:ring-tinta',
  destructive:
    'bg-selo text-white hover:bg-selo/90 focus-visible:ring-selo disabled:bg-selo/50',
};

const sizeStyles: Record<ButtonSize, string> = {
  sm: 'h-8 px-3 text-xs gap-1.5',
  md: 'h-10 px-4 text-sm gap-2',
  lg: 'h-12 px-6 text-base gap-2',
};

const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  (
    { variant = 'primary', size = 'md', className = '', children, ...props },
    ref
  ) => {
    return (
      <button
        ref={ref}
        className={`inline-flex items-center justify-center rounded-lg font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-60 ${variantStyles[variant]} ${sizeStyles[size]} ${className}`}
        {...props}
      >
        {children}
      </button>
    );
  }
);

Button.displayName = 'Button';

export { Button };
export type { ButtonProps, ButtonVariant, ButtonSize };
