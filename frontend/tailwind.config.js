/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        teal: {
          500: '#14b8a6',
          600: '#0f9f95',
        },
        navy: '#0f2d52',
        mint: '#dff8f3',
        danger: '#ef4444',
        purpleBadge: '#a855f7',
        orangeBadge: '#f97316',
        blueBadge: '#3b82f6',
        greenBadge: '#10b981'
      },
      fontFamily: {
        sans: ['Inter', 'Roboto', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
