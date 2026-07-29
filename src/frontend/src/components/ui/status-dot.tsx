import type { ReactNode } from 'react';

type StatusColor = 'green' | 'yellow' | 'red' | 'gray';
type StatusSize = 'sm' | 'md';

interface StatusDotProps {
  color: StatusColor;
  label?: string;
  pulse?: boolean;
  size?: StatusSize;
}

const colorClasses: Record<StatusColor, string> = {
  green: 'bg-success',
  yellow: 'bg-warning',
  red: 'bg-error',
  gray: 'bg-ink-tertiary',
};

const pulseClasses: Record<StatusColor, string> = {
  green: 'bg-success/40',
  yellow: 'bg-warning/40',
  red: 'bg-error/40',
  gray: 'bg-ink-tertiary/40',
};

const sizeClasses: Record<StatusSize, { dot: string; text: string }> = {
  sm: { dot: 'h-2 w-2', text: 'text-xs' },
  md: { dot: 'h-2.5 w-2.5', text: 'text-sm' },
};

export function StatusDot({ color, label, pulse = false, size = 'md' }: StatusDotProps) {
  const s = sizeClasses[size];

  return (
    <span className="inline-flex items-center gap-2">
      <span className="relative flex items-center justify-center">
        {pulse && (
          <span className={`absolute ${s.dot} animate-ping rounded-full ${pulseClasses[color]}`} />
        )}
        <span className={`relative ${s.dot} rounded-full ${colorClasses[color]}`} />
      </span>
      {label && <span className={`${s.text} text-ink-secondary`}>{label}</span>}
    </span>
  );
}
