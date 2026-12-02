import { useAuthStore } from '../../store/auth'

const Account = () => {
  const username = useAuthStore((state) => state.user().username)

  return (
    <>
      <h1 className="h3">Hi {username}</h1>
      <p>See your account and orders here.</p>
    </>
  )
}

export default Account
