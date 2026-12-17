#!/usr/bin/env node
/**
 * Contrôle après build (mesure de sécurité n° 2) : le dossier dist/ est public, il ne doit
 * contenir aucune clé ni aucun secret. Le script échoue (code 1) à la moindre trouvaille,
 * ce qui fait échouer `npm run build`.
 */
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { join, extname } from 'node:path'

const DOSSIER = process.argv[2] || 'dist'
const EXTENSIONS = new Set(['.js', '.mjs', '.css', '.html', '.json', '.map', '.txt', '.svg', '.webmanifest'])

const MOTIFS = [
  ['clé Google (AIza…)', /AIza[0-9A-Za-z_-]{30,}/],
  ['clé de type « sk-… »', /\bsk-[A-Za-z0-9_-]{20,}/],
  ['jeton GitHub', /\bgh[pousr]_[A-Za-z0-9]{30,}/],
  ['clé d’accès AWS', /\bAKIA[0-9A-Z]{16}\b/],
  ['jeton Slack', /\bxox[abprs]-[A-Za-z0-9-]{10,}/],
  ['clé privée', /-----BEGIN [A-Z ]*PRIVATE KEY-----/],
  ['jeton JWT', /\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}/],
  ['mention « SECRET_KEY »', /SECRET_KEY/],
  ['mention « api_key »', /api[_-]?key\s*["'`]?\s*[:=]/i],
  ['secret/clé/jeton suivi d’une longue valeur',
    /(?:secret|api[_-]?key|token|passw(?:or)?d|private[_-]?key)["'`]?\s*[:=]\s*["'`][A-Za-z0-9+/_=-]{24,}["'`]/i],
]

function* fichiers(dossier) {
  for (const nom of readdirSync(dossier)) {
    const chemin = join(dossier, nom)
    if (statSync(chemin).isDirectory()) yield* fichiers(chemin)
    else if (EXTENSIONS.has(extname(nom))) yield chemin
  }
}

let trouvailles = 0
let examines = 0
try {
  for (const chemin of fichiers(DOSSIER)) {
    examines += 1
    if (chemin.endsWith('.map')) {
      console.error(`✗ ${chemin} : sourcemap publiée (build.sourcemap doit rester à false)`)
      trouvailles += 1
      continue
    }
    const contenu = readFileSync(chemin, 'utf8')
    for (const [libelle, motif] of MOTIFS) {
      const m = contenu.match(motif)
      if (m) {
        trouvailles += 1
        console.error(`✗ ${chemin} : ${libelle} → « ${m[0].slice(0, 40)}… »`)
      }
    }
  }
} catch (e) {
  console.error(`Impossible de lire ${DOSSIER}/ : ${e.message}`)
  process.exit(1)
}

if (trouvailles) {
  console.error(`\n${trouvailles} secret(s) potentiel(s) dans ${DOSSIER}/ — build refusé.`)
  process.exit(1)
}
console.log(`✓ Aucun secret détecté dans ${DOSSIER}/ (${examines} fichiers examinés).`)
