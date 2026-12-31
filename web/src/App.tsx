import { useState } from 'react'
import { Login } from './Login'
import { Workspace } from './Workspace'

export default function App() {
  // Start with the workspace. If the server says "not logged in", show the login page.
  const [loggedIn, setLoggedIn] = useState(true)

  return loggedIn ? (
    <Workspace onLoggedOut={() => setLoggedIn(false)} />
  ) : (
    <Login onLoggedIn={() => setLoggedIn(true)} />
  )
}
