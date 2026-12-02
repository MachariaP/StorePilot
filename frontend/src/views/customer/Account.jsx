import { useOutletContext } from 'react-router-dom'

const Account = () => {
  const profile = useOutletContext()

  return (
    <>
      <h1 className="h3">Hi {profile.data?.full_name}</h1>
      <p>See your account and orders here.</p>
    </>
  )
}

export default Account
