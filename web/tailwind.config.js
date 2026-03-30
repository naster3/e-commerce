export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#111111',
        sand: '#f7f7f5',
        clay: '#2f6bff',
        surface: '#ffffff',
        muted: '#5c5c5c',
        line: '#e7e7e4',
        success: '#1f8a4d',
        danger: '#d92d20',
        primary: {
          50: '#eef3ff',
          100: '#dbe7ff',
          200: '#bfd3ff',
          300: '#95b6ff',
          400: '#6f97ff',
          500: '#2f6bff',
          600: '#2553d9',
          700: '#1f46b2',
          800: '#1b3a8d',
          900: '#172f70',
        },
      },
      fontFamily: {
        sans: ['Manrope', 'sans-serif'],
        serif: ['Cormorant Garamond', 'serif'],
      },
      boxShadow: {
        soft: '0 6px 20px rgba(0, 0, 0, 0.06)',
        card: '0 2px 10px rgba(0, 0, 0, 0.05)',
        luxe: '0 24px 60px rgba(17, 17, 17, 0.14)',
      },
      borderRadius: {
        xl: '1rem',
      },
    },
  },
  plugins: [],
};
