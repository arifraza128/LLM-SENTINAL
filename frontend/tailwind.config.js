/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"General Sans"', 'Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
      colors: {
        ink: '#1F1F1F',
        cream: '#F6F7ED',
        mist: '#F4F4F4',
        muted: '#6E6E6E',
        hairline: '#EAEAEA',
        online: '#52B788',
      },
    },
  },
  plugins: [],
};
