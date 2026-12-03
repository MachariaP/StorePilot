import { errorText } from './errorText'
import createClient from './useAxios'

// How long we keep asking before leaving it to the buyer
export const WAIT_SECONDS = 90

// Asks how the last prompt went, without sending another
export const checkMpesa = async (orderId) => createClient().post(`mpesa/${encodeURIComponent(orderId)}/status/`)
  .then(({ data }) => (data.status === 'sent' ? 'pending' : data.status), () => 'pending')

// Sends the prompt, then asks how it went until there is an answer. Returns 'paid', 'failed' or 'pending'.
export const payWithMpesa = async (orderId, phone, { tries = 18, wait = 5000 } = {}) => {
  const path = `mpesa/${encodeURIComponent(orderId)}/`
  try {
    let { status } = (await createClient().post(path, { phone })).data
    for (let i = 0; i < tries && (status === 'sent' || status === 'pending'); i += 1) {
      await new Promise((done) => setTimeout(done, wait))
      // one failed check is not an answer; keep asking
      status = await createClient().post(`${path}status/`).then(({ data }) => data.status, () => 'pending')
    }
    return { status: status === 'sent' ? 'pending' : status, error: null }
  } catch (error) {
    const detail = error.response?.status === 500 ? null : error.response?.data
    return { status: null, error: detail ? errorText(detail.detail ?? detail) : 'Could not start the M-Pesa payment.' }
  }
}
