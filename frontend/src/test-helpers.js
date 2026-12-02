const part = (value) => Buffer.from(JSON.stringify(value)).toString('base64url')

export const fakeToken = (secondsFromNow, claims = {}) =>
  `${part({ alg: 'HS256' })}.${part({ exp: Math.floor(Date.now() / 1000) + secondsFromNow, ...claims })}.x`
