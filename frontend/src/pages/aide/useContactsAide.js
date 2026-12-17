import { useEffect, useState } from 'react'
import api from '../../api/client'

/** Charge les contacts d'assistance (administrateurs et RH) quand `actif` est vrai. */
export default function useContactsAide(actif) {
  const [etat, setEtat] = useState({ statut: actif ? 'chargement' : 'inactif', contacts: null })

  useEffect(() => {
    if (!actif) return undefined
    let annule = false
    api
      .get('/aide/contacts/')
      .then(({ data }) => {
        if (!annule) setEtat({ statut: 'ok', contacts: data })
      })
      .catch(() => {
        if (!annule) setEtat({ statut: 'erreur', contacts: null })
      })
    return () => {
      annule = true
    }
  }, [actif])

  return etat
}
