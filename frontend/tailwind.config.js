/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        nunito: ["Nunito", "sans-serif"],
      },
      colors: {
        starfield: "#0D1B2A",
        amber:     "#F5A623",
        teal:      "#2DD4BF",
      },
    },
  },
  plugins: [],
};
