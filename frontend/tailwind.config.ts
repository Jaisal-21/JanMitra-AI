import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/features/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: "#123B66",
          50: "#EFF5FB",
          100: "#DCE9F7",
          200: "#B8D2EE",
          600: "#174B82",
          700: "#123B66",
          800: "#0D2C4D",
          900: "#091E35",
        },
        secondary: "#2563EB",
        saffron: {
          DEFAULT: "#F58A24",
          50: "#FFF5EB",
          100: "#FFE7CE",
          500: "#F58A24",
          600: "#DC7210",
        },
        emeraldBrand: "#15803D",
        surface: "#F8FAFC",
        ink: "#172033",
      },
      fontFamily: {
        sans: [
          "Inter",
          "Noto Sans Tamil",
          "Noto Sans Devanagari",
          "system-ui",
          "-apple-system",
          "Segoe UI",
          "sans-serif",
        ],
      },
      borderRadius: {
        xl: "0.9rem",
        "2xl": "1.2rem",
      },
      boxShadow: {
        card: "0 1px 3px rgba(18, 59, 102, 0.06), 0 4px 14px rgba(18, 59, 102, 0.04)",
        elevated: "0 10px 30px rgba(18, 59, 102, 0.10)",
      },
    },
  },
  plugins: [],
};

export default config;
