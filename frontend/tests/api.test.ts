import { describe, expect, it, vi } from 'vitest'

import { fetchDashboard } from '../src/api/dashboard'

describe('dashboard api client', () => {
  it('fetches dashboard data', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({ overview: { host_total: 20 } }),
      }),
    )

    const payload = await fetchDashboard()
    expect(payload.overview.host_total).toBe(20)
  })
})
