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
        brand: {
          50: '#e6f4f1',
          100: '#c2e5dd',
          200: '#99d4c6',
          300: '#70c3af',
          400: '#47b298',
          500: '#1f9f80',
          600: '#15876c',
          700: '#0F6E56', // Main deep teal accent
          800: '#0a5542',
          900: '#063c2e',
          DEFAULT: '#0F6E56',
        },
        esi: {
          1: '#dc2626', // ESI 1: red-600
          2: '#f97316', // ESI 2: orange-500
          3: '#eab308', // ESI 3: amber-400 / yellow-500
          4: '#22c55e', // ESI 4: green-500
          5: '#3b82f6', // ESI 5: blue-500
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
