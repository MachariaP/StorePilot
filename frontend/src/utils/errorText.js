// The API answers with a sentence, or with a list of messages per field
export const errorText = (error) =>
  typeof error === 'string' ? error : Object.values(error ?? {}).map(errorText).filter(Boolean).join(' ')
