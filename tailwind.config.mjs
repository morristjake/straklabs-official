/** @type {import('tailwindcss').Config} */
export default {
  content: ['./src/**/*.{astro,html,js,jsx,md,mdx,svelte,ts,tsx,vue}'],
  theme: {
    extend: {
      colors: {
        bg: {
          DEFAULT: '#08080F',
          2: '#0E0E1A',
          3: '#141424',
        },
        ink: {
          DEFAULT: '#EEEEF8',
          2: '#A8A8C2',
          3: '#9090A8',
        },
        blue: {
          DEFAULT: '#6366F1',
          bright: '#818CF8',
        },
        purple: '#8B5CF6',
        violet: '#A78BFA',
        green: '#10B981',
        amber: '#F59E0B',
        red: '#EF4444',
        rule: 'rgba(255,255,255,0.08)',
        'rule-2': 'rgba(255,255,255,0.04)',
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', '-apple-system', 'sans-serif'],
      },
      fontSize: {
        'display': ['56px', { lineHeight: '1.05', letterSpacing: '-0.04em', fontWeight: '700' }],
        'display-sm': ['36px', { lineHeight: '1.1', letterSpacing: '-0.04em', fontWeight: '700' }],
        'h2': ['40px', { lineHeight: '1.15', letterSpacing: '-0.03em', fontWeight: '700' }],
        'h2-sm': ['28px', { lineHeight: '1.2', letterSpacing: '-0.03em', fontWeight: '700' }],
        'h3': ['24px', { lineHeight: '1.25', letterSpacing: '-0.02em', fontWeight: '600' }],
        'h3-sm': ['20px', { lineHeight: '1.3', letterSpacing: '-0.02em', fontWeight: '600' }],
        'body': ['17px', { lineHeight: '1.65' }],
        'body-sm': ['16px', { lineHeight: '1.65' }],
        'small': ['14px', { lineHeight: '1.5', fontWeight: '500' }],
        'eyebrow': ['12px', { lineHeight: '1.4', letterSpacing: '0.12em', fontWeight: '600' }],
      },
      maxWidth: {
        content: '1200px',
        prose: '760px',
      },
      borderRadius: {
        card: '12px',
        btn: '8px',
      },
      backgroundImage: {
        'gradient-primary': 'linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%)',
        'gradient-hero': 'linear-gradient(135deg, #6366F1 0%, #A78BFA 100%)',
        'glow-soft': 'radial-gradient(circle at 50% 0%, rgba(99,102,241,0.35), transparent 60%)',
      },
      boxShadow: {
        'btn': '0 1px 2px rgba(0,0,0,0.4), 0 4px 12px rgba(99,102,241,0.25)',
        'btn-hover': '0 2px 4px rgba(0,0,0,0.4), 0 8px 24px rgba(99,102,241,0.4)',
        'card': '0 1px 0 rgba(255,255,255,0.04) inset',
      },
      keyframes: {
        'fade-in-up': {
          '0%': { opacity: '0', transform: 'translateY(12px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
      },
      animation: {
        'fade-in-up': 'fade-in-up 600ms ease-out both',
      },
    },
  },
  plugins: [],
};
