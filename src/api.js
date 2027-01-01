import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1/',
  xsrfCookieName: 'csrftoken',
  xsrfHeaderName: 'X-CSRFToken'
})

export default api

/** Turns any failed request into a list of messages for the reader. */
export function errorMessages(error) {
  const data = error.response?.data
  if (error.response?.status >= 500 || !data || typeof data !== 'object') {
    return ['Something went wrong. Please try again.']
  }
  return Object.entries(data).flatMap(([field, messages]) =>
    [messages].flat().map((message) => {
      const text = typeof message === 'string' ? message : JSON.stringify(message)
      return ['detail', 'non_field_errors'].includes(field) || /^\d+$/.test(field) ? text : `${field}: ${text}`
    })
  )
}
