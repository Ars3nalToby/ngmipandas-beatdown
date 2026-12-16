// Build-time Tailwind (see scripts/build.mjs). Same defaults the play CDN used: default theme, no plugins.
module.exports = {
  content: ['./index.html'],
  theme: { extend: {} },
  plugins: [],
};
