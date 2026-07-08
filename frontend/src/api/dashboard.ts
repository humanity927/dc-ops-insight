export interface NamedValue {
  name: string
  value: number
}

export interface SeriesPoint {
  time: string
  value: number
}

export interface HostState {
  hostid: string
  hostname: string
  room: string
  rack: string
  model: string
  score: number
  risk: number
  status: 'healthy' | 'warning' | 'critical'
}

export interface AlertItem {
  time: string
  hostid: string
  hostname: string
  room: string
  level: 'warning' | 'critical'
  message: string
}

export interface DiskTopItem {
  hostid: string
  read: number
  write: number
}

export interface DashboardData {
  project: {
    name: string
    name_cn: string
  }
  overview: {
    host_total: number
    online_hosts: number
    metric_total: number
    sample_total: number
    alert_total: number
    health_score: number
    healthy_hosts: number
    latest_time: string
  }
  room_distribution: NamedValue[]
  model_distribution: NamedValue[]
  trend: {
    cpu: SeriesPoint[]
    memory: SeriesPoint[]
    disk: SeriesPoint[]
  }
  network: {
    inbound: SeriesPoint[]
    outbound: SeriesPoint[]
  }
  disk_top: DiskTopItem[]
  risk_ranking: HostState[]
  host_matrix: HostState[]
  alerts: AlertItem[]
}

export async function fetchDashboard(): Promise<DashboardData> {
  const response = await fetch('/api/dashboard')
  if (!response.ok) {
    throw new Error(`Dashboard API failed: ${response.status}`)
  }
  return response.json()
}
