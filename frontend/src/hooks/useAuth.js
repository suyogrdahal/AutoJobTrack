import { useState, useEffect } from 'react'
import { me as fetchMe, logout as doLogout } from '../services/auth'

export default function useAuth(){
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(()=>{
    let mounted = true
    fetchMe().then(data=>{
      if(mounted){
        setUser(data)
        setLoading(false)
      }
    }).catch(()=>{
      if(mounted){ setUser(null); setLoading(false) }
    })
    return ()=>{ mounted = false }
  }, [])

  async function logout(){
    await doLogout()
    setUser(null)
  }

  return { user, setUser, loading, logout }
}
