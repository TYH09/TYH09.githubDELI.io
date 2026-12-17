import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// En-têtes de sécurité servis par `vite preview` (équivalent de public/_headers pour Netlify).
// Volontairement absents du serveur de développement : le rechargement à chaud (HMR) a besoin
// de scripts en ligne et de websockets que le CSP de production interdit.
const ENTETES_SECURITE = {
  'Content-Security-Policy':
    "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; object-src 'none'; frame-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
  'Cross-Origin-Opener-Policy': 'same-origin',
}

const cibleApi = process.env.VITE_API_PROXY_TARGET || 'http://127.0.0.1:8000'

// Proxy /api et /media vers le backend Django, pour éviter tout souci de CORS/URL en dur :
// le frontend appelle simplement des chemins relatifs ("/api/..."). Ainsi les cookies
// d'authentification restent de même origine.
const proxy = {
  '/api': { target: cibleApi, changeOrigin: true },
  '/media': { target: cibleApi, changeOrigin: true },
}

export default defineConfig({
  plugins: [react()],
  build: {
    // Pas de sourcemaps en production : le code source d'origine ne doit pas être lisible depuis le site.
    sourcemap: false,
  },
  server: { port: 5173, proxy },
  preview: { port: 4173, proxy, headers: ENTETES_SECURITE },
})
