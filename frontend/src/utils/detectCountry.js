const position = () =>
  new Promise((resolve, reject) => navigator.geolocation.getCurrentPosition(resolve, reject, { timeout: 10000 }))

// Only on the shopper's request: sends an approximate position (about 10 km) to OpenStreetMap
export const detectCountry = async () => {
  const { coords } = await position()
  const query = new URLSearchParams({
    format: 'json', zoom: '3', 'accept-language': 'en',
    lat: coords.latitude.toFixed(1), lon: coords.longitude.toFixed(1),
  })
  const response = await fetch(`https://nominatim.openstreetmap.org/reverse?${query}`)
  if (!response.ok) throw new Error(`Location lookup failed: ${response.status}`)
  const country = (await response.json()).address?.country
  if (!country) throw new Error('No country found for this location')
  return country
}
