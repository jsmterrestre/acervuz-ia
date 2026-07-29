# tailwind.config.ts — acervuz.ia extension

Snippet para plugar diretamente no `theme.extend` do `tailwind.config.ts` do Next.js.

```ts
import type { Config } from 'tailwindcss'

const config: Config = {
  content: ['./src/**/*.{ts,tsx,mdx}'],
  theme: {
    extend: {
      colors: {
        tinta: {
          DEFAULT: '#17233D',
          light:   '#2A3852',
          dark:    '#0D1629',
        },
        ochre: {
          DEFAULT: '#B8863A',
          light:   '#D4A24C',
          dark:    '#8F6726',
        },
        parchment: {
          DEFAULT: '#F4F1EA',
          soft:    '#FAF8F3',
          muted:   '#F1EEE6',
        },
        ink: {
          primary:   '#17233D',
          secondary: '#4A5468', // Pedra
          tertiary:  '#8A93A3', // Giz
          inverse:   '#F4F1EA',
        },
        border: {
          DEFAULT: '#E2DFD6',
          strong:  '#C9C4B6',
        },
        carimbo: '#2F7D5B', // success
        selo:    '#B23A3A', // error
        info:    '#2D5B8A',

        // Product-specific
        citation: {
          DEFAULT: '#B8863A',
          bg:      '#FAF2DF',
          border:  '#D4A24C',
        },
      },

      fontFamily: {
        display: ['Fraunces', 'DM Serif Display', 'Georgia', 'serif'],
        sans:    ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono:    ['JetBrains Mono', 'Fira Code', 'ui-monospace', 'Menlo', 'monospace'],
      },

      fontSize: {
        'display': ['2.75rem', { lineHeight: '1.1', letterSpacing: '-0.02em', fontWeight: '600' }],
      },

      letterSpacing: {
        'tightest': '-0.03em',
        'display':  '-0.02em',
      },

      boxShadow: {
        'ink-sm': '0 1px 2px rgba(23, 35, 61, 0.06)',
        'ink-md': '0 4px 12px rgba(23, 35, 61, 0.08), 0 1px 2px rgba(23, 35, 61, 0.04)',
        'ink-lg': '0 12px 24px rgba(23, 35, 61, 0.10), 0 4px 6px rgba(23, 35, 61, 0.05)',
        'ink-xl': '0 24px 48px rgba(23, 35, 61, 0.14)',
      },

      backgroundImage: {
        'gradient-ink':   'linear-gradient(135deg, #17233D 0%, #0D1629 100%)',
        'gradient-ochre': 'linear-gradient(135deg, #D4A24C 0%, #B8863A 100%)',
      },

      borderRadius: {
        'xl':  '16px',
        '2xl': '24px',
      },

      width: {
        'sidebar-left':  '280px',
        'sidebar-right': '320px',
      },

      maxWidth: {
        'content':      '1280px',
        'chat-message': '680px',
      },
    },
  },
  plugins: [],
}

export default config
```

## Migração rápida das classes antigas

| Antigo (Acervus.ai) | Novo (acervuz.ia) |
|---|---|
| `bg-[#0B1F3A]` / `bg-primary` | `bg-tinta` |
| `text-[#C8A24A]` / `text-accent` | `text-ochre` |
| `bg-[#F8FAFC]` / `bg-bg-secondary` | `bg-parchment` |
| `text-[#0F172A]` | `text-ink-primary` |
| `text-[#334155]` | `text-ink-secondary` |
| `text-[#64748B]` | `text-ink-tertiary` |
| `border-[#E2E8F0]` | `border-border` |
| `text-[#059669]` | `text-carimbo` |
| `text-[#DC2626]` | `text-selo` |
| `font-sans` (Inter) | mantém — agora body/UI |
| titulos longos / hero | `font-display` (Fraunces) |

## Fontes — como carregar no Next.js

```ts
// app/layout.tsx
import { Inter, Fraunces, JetBrains_Mono } from 'next/font/google'

const inter     = Inter({ subsets: ['latin', 'latin-ext'], variable: '--font-sans' })
const fraunces  = Fraunces({ subsets: ['latin', 'latin-ext'], variable: '--font-display', weight: ['500','600','700'] })
const mono      = JetBrains_Mono({ subsets: ['latin'], variable: '--font-mono' })
```
