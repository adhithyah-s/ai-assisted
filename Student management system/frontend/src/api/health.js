import { client } from './client.js'

export async function getHealth(signal) {
  const response = await client.get('/health', { signal })
  return response.data
}
