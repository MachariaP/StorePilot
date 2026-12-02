import { useEffect, useState } from 'react'

const Preview = ({ file }) => {
  const [url, setUrl] = useState(null)
  useEffect(() => {
    if (!file) return undefined
    const next = URL.createObjectURL(file)
    setUrl(next)
    return () => {
      URL.revokeObjectURL(next)
      setUrl(null)
    }
  }, [file])
  return url && <img src={url} alt={`Preview of ${file.name}`} width="120" height="120" className="rounded mb-3 d-block" style={{ objectFit: 'cover' }} />
}

export default Preview
