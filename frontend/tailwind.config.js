/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        base: {
          950: "#080B10",
          900: "#0B0F16",
          800: "#111726",
          700: "#171F31",
          600: "#212B40",
        },
        signal: {
          DEFAULT: "#37E6C4",
          dim: "#1E7A69",
        },
        alert: {
          low: "#5B8DEF",
          medium: "#F2B84B",
          high: "#FF7A45",
          critical: "#FF4757",
        },
        ink: {
          100: "#EEF2FA",
          300: "#AAB4C8",
          500: "#6B7690",
          700: "#3E4658",
        },
      },
      fontFamily: {
        mono: ["'JetBrains Mono'", "ui-monospace", "SFMono-Regular", "monospace"],
        sans: ["'Inter'", "system-ui", "sans-serif"],
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(55,230,196,0.15), 0 0 24px rgba(55,230,196,0.08)",
      },
      backgroundImage: {
        grid: "linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px)",
      },
      backgroundSize: {
        grid: "28px 28px",
      },
    },
  },
  plugins: [],
};
