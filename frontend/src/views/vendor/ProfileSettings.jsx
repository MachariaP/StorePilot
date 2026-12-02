import useGet from '../../utils/useGet'
import { SettingsForm } from '../customer/Settings'
import Loaded from '../Loaded'

const ProfileSettings = () => {
  const profile = useGet('user/profile/', { auth: true })

  return (
    <>
      <h1 className="h3 mb-3">Your profile</h1>
      <Loaded result={profile} what="your profile">{(data) => <SettingsForm profile={data} onSaved={profile.reload} />}</Loaded>
    </>
  )
}

export default ProfileSettings
