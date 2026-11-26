/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          950: "#081024",
          900: "#0F172A",
          800: "#162447",
          700: "#1E3A6D",
        },
        brand: {
          purple: "#7C3AED",
          softBlue: "#38BDF8",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        display: ["Plus Jakarta Sans", "Inter", "system-ui", "sans-serif"],
      },
      boxShadow: {
        soft: "0 10px 30px -12px rgba(15, 23, 42, 0.12)",
        card: "0 4px 20px -4px rgba(15, 23, 42, 0.06)",
      },
    },
  },
  plugins: [],
};
