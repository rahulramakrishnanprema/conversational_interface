/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#e8f4ff',
          100: '#d4e9ff',
          200: '#b0d7ff',
          300: '#7dbeff',
          400: '#4a9fff',
          500: '#2b7de6',
          600: '#1d5fbd',
          700: '#164a94',
          800: '#0f3569',
          900: '#0a2447',
        },
        accent: {
          50: '#e6f7ff',
          100: '#b3e5ff',
          200: '#80d4ff',
          300: '#4dc2ff',
          400: '#1ab1ff',
          500: '#009ee6',
          600: '#007bb3',
          700: '#005880',
          800: '#00364d',
          900: '#001a26',
        },
      },
    },
  },
  plugins: [],
};
