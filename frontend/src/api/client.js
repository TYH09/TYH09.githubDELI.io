/**
 * Client HTTP central (axios) : préfixe /api, injecte le jeton d'accès, et
 * tente un rafraîchissement automatique une fois en cas de 401 avant de
 * déconnecter l'utilisateur.
 *
 * Modèle d'authentification (mesure de sécurité n° 8) :
 *  - le jeton d'ACCÈS (15 min) vit uniquement en mémoire JavaScript : jamais
 *    dans localStorage/sessionStorage, donc hors de portée d'un script injecté
 *    qui viderait le stockage du navigateur ;
 *  - le jeton de RAFRAÎCHISSEMENT est un cookie HttpOnly (`gc_refresh`) que le
 *    JavaScript ne peut pas lire ; le navigateur l'envoie seul aux routes /auth/ ;
 *  - protection CSRF : le serveur pose aussi un cookie lisible `gc_csrf` dont la
 *    valeur est renvoyée dans l'en-tête `X-CSRF-Token` pour rafraîchir/déconnecter.
 */
import axios from 'axios'

const COOKIE_CSRF = 'gc_csrf'

// Anciennes clés (versions précédentes) : purgées au chargement pour ne laisser
// aucun jeton en clair dans le navigateur.
for (const cle of ['gc_access_token', 'gc_refresh_token']) {
  try {
    localStorage.removeItem(cle)
  } catch {
    /* stockage indisponible : rien à purger */
  }
}

let jetonAcces = null

export const tokenStorage = {
  getAccess: () => jetonAcces,
  set: (access) => {
    jetonAcces = access
  },
  clear: () => {
    jetonAcces = null
  },
}

function lireCookie(nom) {
  const trouve = document.cookie.split('; ').find((c) => c.startsWith(`${nom}=`))
  return trouve ? decodeURIComponent(trouve.slice(nom.length + 1)) : ''
}

const enteteCsrf = () => ({ 'X-CSRF-Token': lireCookie(COOKIE_CSRF) })

/** Une session peut-elle exister ? (le cookie CSRF est posé à la connexion et effacé à la déconnexion). */
export const sessionPossible = () => !!lireCookie(COOKIE_CSRF)

const api = axios.create({ baseURL: '/api' })

api.interceptors.request.use((config) => {
  const token = tokenStorage.getAccess()
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

let rafraichissementEnCours = null

/** Obtient un nouveau jeton d'accès grâce au cookie de rafraîchissement (appel partagé entre requêtes simultanées). */
export function rafraichirSession() {
  if (!rafraichissementEnCours) {
    rafraichissementEnCours = axios
      .post('/api/auth/token/refresh/', null, { headers: enteteCsrf() })
      .then(({ data }) => {
        tokenStorage.set(data.access)
        return data.access
      })
      .catch((erreur) => {
        tokenStorage.clear()
        throw erreur
      })
      .finally(() => {
        rafraichissementEnCours = null
      })
  }
  return rafraichissementEnCours
}

/** Déconnexion côté serveur (invalide le jeton de rafraîchissement, efface les cookies), puis oubli du jeton en mémoire. */
export async function terminerSession() {
  try {
    await axios.post('/api/auth/logout/', null, { headers: enteteCsrf() })
  } catch {
    /* le serveur peut être injoignable : on oublie quand même la session locale */
  } finally {
    tokenStorage.clear()
  }
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const requeteOriginale = error.config
    const estAppelAuth = requeteOriginale?.url?.includes('/auth/')

    if (error.response?.status === 401 && !requeteOriginale._retry && !estAppelAuth) {
      requeteOriginale._retry = true
      if (!sessionPossible()) {
        tokenStorage.clear()
        return Promise.reject(error)
      }
      try {
        const access = await rafraichirSession()
        requeteOriginale.headers.Authorization = `Bearer ${access}`
        return api(requeteOriginale)
      } catch (erreurRafraichissement) {
        tokenStorage.clear()
        window.location.assign('/connexion')
        return Promise.reject(erreurRafraichissement)
      }
    }
    return Promise.reject(error)
  }
)

/** Récupère TOUTES les pages d'une route paginée (l'API pagine par 20). */
export async function listerTout(url, params = {}) {
  const resultats = []
  for (let page = 1; page < 200; page += 1) {
    const { data } = await api.get(url, { params: { ...params, page } })
    resultats.push(...data.results)
    if (!data.next) break
  }
  return resultats
}

/** Message lisible quand le serveur répond sans JSON (page HTML d'erreur, corps vide). */
function messageServeur(status) {
  if (status === 400) return "Le serveur a refusé la requête (adresse non autorisée). Contactez l'administrateur."
  if (status === 403) return "Accès refusé."
  if (status === 404) return 'Service introuvable. Contactez l’administrateur.'
  if (status >= 500) return 'Erreur du serveur. Réessayez plus tard ou contactez l’administrateur.'
  return "Une erreur inconnue s'est produite."
}

/** Extrait un message d'erreur lisible d'une réponse DRF (detail, non_field_errors, ou premier champ en erreur). */
export function messageErreur(error) {
  const status = error?.response?.status
  const data = error?.response?.data
  if (!error?.response) return "Le serveur est injoignable. Vérifiez votre connexion ou réessayez dans un instant."
  if (typeof data === 'string' && /^\s*<(!doctype|html|body)/i.test(data)) return messageServeur(status)
  if (!data) return messageServeur(status)
  if (typeof data === 'string') return data
  if (data.detail) return Array.isArray(data.detail) ? data.detail.join(' ') : data.detail
  if (data.non_field_errors) return data.non_field_errors.join(' ')
  const premiereCle = Object.keys(data)[0]
  if (premiereCle) {
    const valeur = data[premiereCle]
    return `${premiereCle} : ${Array.isArray(valeur) ? valeur.join(' ') : valeur}`
  }
  return "Une erreur inconnue s'est produite."
}

export default api
