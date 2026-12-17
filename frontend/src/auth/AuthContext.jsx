/**
 * Contexte d'authentification : connexion/déconnexion, profil courant
 * (avec rôle — RBAC) et soldes de congés de l'année en cours.
 */
import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'
import api, { messageErreur, rafraichirSession, sessionPossible, terminerSession, tokenStorage } from '../api/client'
import { useI18n } from '../i18n/I18nContext'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [profil, setProfil] = useState(null)
  const [soldes, setSoldes] = useState([])
  const { t } = useI18n()
  // Chargement initial seulement si une session peut exister (cookie de session présent) :
  // le jeton d'accès n'étant qu'en mémoire, on le récupère par un rafraîchissement silencieux.
  const [chargementInitial, setChargementInitial] = useState(() => sessionPossible())
  const [erreurConnexion, setErreurConnexion] = useState('')
  // Vrai après un clic sur « Déconnexion » : évite que la garde de route
  // mémorise la page quittée comme destination de retour pour le compte
  // suivant (qui pourrait ne pas avoir le droit d'y accéder).
  const deconnexionVolontaire = useRef(false)

  const chargerMoi = useCallback(async () => {
    const { data } = await api.get('/me/')
    setProfil(data.profil)
    setSoldes(data.soldes)
    return data.profil
  }, [])

  useEffect(() => {
    if (!sessionPossible()) return
    rafraichirSession()
      .then(chargerMoi)
      .catch(() => tokenStorage.clear()) // session invalide/expirée : on repart d'une session vierge
      .finally(() => setChargementInitial(false))
  }, [chargerMoi])

  const connecter = useCallback(
    async (username, password) => {
      setErreurConnexion('')
      try {
        const { data } = await api.post('/auth/token/', { username, password })
        tokenStorage.set(data.access)
        deconnexionVolontaire.current = false
        await chargerMoi()
        return true
      } catch (err) {
        const statut = err.response?.status
        setErreurConnexion(
          statut === 401
            ? t('Identifiants incorrects.')
            : statut === 429
              ? t('Trop de tentatives de connexion échouées. Réessayez dans quelques minutes.')
              : messageErreur(err)
        )
        return false
      }
    },
    [chargerMoi, t]
  )

  const deconnecter = useCallback(() => {
    deconnexionVolontaire.current = true
    terminerSession()
    setProfil(null)
    setSoldes([])
  }, [])

  const valeur = useMemo(
    () => ({
      profil,
      soldes,
      estConnecte: !!profil,
      chargementInitial,
      erreurConnexion,
      connecter,
      deconnecter,
      rafraichirProfil: chargerMoi,
      aDeconnecteVolontairement: () => deconnexionVolontaire.current,
    }),
    [profil, soldes, chargementInitial, erreurConnexion, connecter, deconnecter, chargerMoi]
  )

  return <AuthContext.Provider value={valeur}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth doit être utilisé à l’intérieur de <AuthProvider>.')
  return ctx
}
