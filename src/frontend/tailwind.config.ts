import type { Config } from 'tailwindcss';
import defaultTheme from 'tailwindcss/defaultTheme';

const config: Config = {
  content: [
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        // Brand (primary: Tinta — ink blue)
        tinta: {
          DEFAULT: '#17233D',
          light: '#2A3852',
          dark: '#0D1629',
        },
        // Brand (accent: Ocre Toga)
        ochre: {
          DEFAULT: '#B8863A',
          light: '#D4A24C',
          dark: '#8F6726',
        },
        // Warm-paper surfaces
        parchment: {
          DEFAULT: '#F4F1EA',
          soft: '#FAF8F3',
          muted: '#F1EEE6',
        },
        // Neutral surface (pure white cards)
        surface: {
          DEFAULT: '#FFFFFF',
          muted: '#F1EEE6',
        },
        // Text tokens
        ink: {
          DEFAULT: '#17233D',
          primary: '#17233D',
          secondary: '#4A5468', // Pedra
          tertiary: '#8A93A3', // Giz
          inverse: '#F4F1EA',
        },
        // Borders (warm, not cool grey)
        border: {
          DEFAULT: '#E2DFD6',
          strong: '#C9C4B6',
        },
        // Semantic
        carimbo: {
          DEFAULT: '#2F7D5B',
          bg: '#EAF3EE',
        },
        selo: {
          DEFAULT: '#B23A3A',
          bg: '#F7E7E4',
        },
        info: {
          DEFAULT: '#2D5B8A',
          bg: '#E6EEF5',
        },
        // Aliases for semantic intent (keep colors we already use in code)
        success: {
          DEFAULT: '#2F7D5B',
        },
        warning: {
          DEFAULT: '#B8863A',
        },
        error: {
          DEFAULT: '#B23A3A',
        },
        // Citation (product-specific)
        citation: {
          DEFAULT: '#B8863A',
          bg: '#FAF2DF',
          border: '#D4A24C',
        },
      },
      fontFamily: {
        display: ['var(--font-display)', 'Fraunces', 'DM Serif Display', 'Georgia', 'serif'],
        sans: ['var(--font-sans)', 'Inter', ...defaultTheme.fontFamily.sans],
        mono: ['var(--font-mono)', 'JetBrains Mono', 'Fira Code', ...defaultTheme.fontFamily.mono],
      },
      fontSize: {
        display: ['2.75rem', { lineHeight: '1.1', letterSpacing: '-0.02em', fontWeight: '600' }],
      },
      letterSpacing: {
        tightest: '-0.03em',
        display: '-0.02em',
      },
      boxShadow: {
        'ink-sm': '0 1px 2px rgba(23, 35, 61, 0.06)',
        'ink-md': '0 4px 12px rgba(23, 35, 61, 0.08), 0 1px 2px rgba(23, 35, 61, 0.04)',
        'ink-lg': '0 12px 24px rgba(23, 35, 61, 0.10), 0 4px 6px rgba(23, 35, 61, 0.05)',
        'ink-xl': '0 24px 48px rgba(23, 35, 61, 0.14)',
      },
      backgroundImage: {
        'gradient-ink': 'linear-gradient(135deg, #17233D 0%, #0D1629 100%)',
        'gradient-ochre': 'linear-gradient(135deg, #D4A24C 0%, #B8863A 100%)',
      },
      borderRadius: {
        xl: '16px',
        '2xl': '24px',
      },
      width: {
        'sidebar-left': '280px',
        'sidebar-right': '320px',
      },
      maxWidth: {
        content: '1280px',
        'chat-message': '680px',
      },
    },
  },
  plugins: [],
};

export default config;
