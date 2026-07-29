'use client';

import { forwardRef, type SelectHTMLAttributes, type ReactNode } from 'react';

export interface DropdownOption {
  value: string;
  label: string;
  icon?: ReactNode;
}

interface DropdownProps extends Omit<SelectHTMLAttributes<HTMLSelectElement>, 'children'> {
  label?: string;
  options: DropdownOption[];
  placeholder?: string;
  error?: string;
}

export const Dropdown = forwardRef<HTMLSelectElement, DropdownProps>(
  ({ label, options, placeholder, error, disabled, className = '', id, ...props }, ref) => {
    const inputId = id || (label ? label.toLowerCase().replace(/\s+/g, '-') : undefined);

    return (
      <div className="flex flex-col gap-1.5">
        {label && (
          <label htmlFor={inputId} className="text-sm font-medium text-ink-secondary">
            {label}
          </label>
        )}
        <select
          ref={ref}
          id={inputId}
          disabled={disabled}
          className={`h-10 w-full rounded-lg border px-3 text-sm transition-colors ${
            error
              ? 'border-error text-error focus:ring-error/20'
              : 'border-border text-ink-primary focus:border-tinta focus:ring-tinta/10'
          } bg-white focus:outline-none focus:ring-2 disabled:cursor-not-allowed disabled:bg-parchment-muted disabled:text-ink-tertiary ${className}`}
          {...props}
        >
          {placeholder && (
            <option value="" disabled>
              {placeholder}
            </option>
          )}
          {options.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
        {error && <p className="text-xs text-error">{error}</p>}
      </div>
    );
  }
);
Dropdown.displayName = 'Dropdown';
