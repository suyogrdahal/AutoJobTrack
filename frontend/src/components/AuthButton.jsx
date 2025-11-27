import React from 'react'
import useAuth from '../hooks/useAuth'
import { startLogin } from '../services/auth'

export default function AuthButton(){
  const { user, loading, logout } = useAuth()

  if(loading) return <button disabled>Checking...</button>

  if(!user) return <button onClick={()=>startLogin(false)}>Login with Google</button>

  return (
    <div>
      <span>{user.user_id ? `User: ${user.user_id}` : 'Logged in'}</span>
      <button onClick={()=>startLogin(true)}>Re-authorize</button>
      <button onClick={logout}>Logout</button>
    </div>
  )
}
