import React from 'react'
import { Link, NavLink } from 'react-router-dom'
import AuthButton from './AuthButton'

export default function Header(){
  return (
    <header style={{ display: 'flex', alignItems: 'center', gap: 16, padding: 12, borderBottom: '1px solid #eee' }}>
      <h2 style={{ margin: 0 }}><Link to="/">AutoJobTrack</Link></h2>
      <nav style={{ display: 'flex', gap: 12, marginLeft: 8 }}>
        <NavLink to="/" style={({isActive})=>({ textDecoration: isActive ? 'underline' : 'none' })}>Home</NavLink>
        <NavLink to="/applications" style={({isActive})=>({ textDecoration: isActive ? 'underline' : 'none' })}>Applications</NavLink>
      </nav>
      <div style={{ marginLeft: 'auto' }}>
        <AuthButton />
      </div>
    </header>
  )
}
