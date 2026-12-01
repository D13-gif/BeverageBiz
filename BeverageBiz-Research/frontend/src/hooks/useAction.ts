import { useCallback, useState } from 'react'

export function useAction() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const run = useCallback(
    async <T,>(action: () => Promise<T>, successMessage = ''): Promise<T | undefined> => {
      setLoading(true)
      setError('')
      setSuccess('')
      try {
        const result = await action()
        setSuccess(successMessage)
        return result
      } catch (reason) {
        setError(reason instanceof Error ? reason.message : 'Terjadi kesalahan yang tidak diketahui.')
        return undefined
      } finally {
        setLoading(false)
      }
    },
    [],
  )

  return { loading, error, success, run, setError, setSuccess }
}
