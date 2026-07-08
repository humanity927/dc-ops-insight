<script setup lang="ts">
import type { EChartsOption } from 'echarts'
import {
  Activity,
  AlertTriangle,
  Database,
  Gauge,
  HardDrive,
  LayoutDashboard,
  Server,
  Wifi,
} from '@lucide/vue'
import { computed, onMounted, onUnmounted, ref } from 'vue'

import { fetchDashboard, type DashboardData } from '../api/dashboard'
import ChartBox from '../components/charts/ChartBox.vue'
import PanelShell from '../components/PanelShell.vue'
import StatPill from '../components/StatPill.vue'

const dashboard = ref<DashboardData | null>(null)
const loading = ref(true)
const error = ref('')
const now = ref(new Date())
let timer: number | undefined

const axisStyle = {
  axisLine: { lineStyle: { color: 'rgba(126, 231, 255, 0.28)' } },
  axisLabel: { color: 'rgba(226, 247, 255, 0.72)' },
  splitLine: { lineStyle: { color: 'rgba(126, 231, 255, 0.08)' } },
}

const tooltip: EChartsOption['tooltip'] = {
  trigger: 'axis' as const,
  backgroundColor: 'rgba(5, 18, 32, 0.94)',
  borderColor: 'rgba(48, 220, 255, 0.48)',
  textStyle: { color: '#e8fbff' },
}

async function loadDashboard() {
  try {
    dashboard.value = await fetchDashboard()
    error.value = ''
  } catch (err) {
    error.value = err instanceof Error ? err.message : '大屏数据加载失败'
  } finally {
    loading.value = false
  }
}

function lineSeries(points: { time: string; value: number }[], name: string, color: string) {
  return {
    name,
    type: 'line' as const,
    smooth: true,
    symbol: 'none',
    data: points.map((item) => [item.time, item.value]),
    lineStyle: { width: 2.5, color },
    areaStyle: { color: `${color}24` },
  }
}

const trendOption = computed<EChartsOption>(() => {
  const data = dashboard.value
  return {
    color: ['#21e6ff', '#8e6dff', '#ff9f3d'],
    tooltip,
    legend: { top: 4, right: 10, textStyle: { color: '#d9f8ff' } },
    grid: { top: 42, right: 24, bottom: 34, left: 48 },
    xAxis: { type: 'category', ...axisStyle },
    yAxis: { type: 'value', ...axisStyle },
    series: data
      ? [
          lineSeries(data.trend.cpu, 'CPU 平均', '#21e6ff'),
          lineSeries(data.trend.memory, '内存平均', '#8e6dff'),
          lineSeries(data.trend.disk, '磁盘平均', '#ff9f3d'),
        ]
      : [],
  }
})

const roomOption = computed<EChartsOption>(() => ({
  tooltip: { trigger: 'item' as const },
  legend: { orient: 'vertical', right: 4, top: 'middle', textStyle: { color: '#d9f8ff' } },
  series: [
    {
      type: 'pie',
      radius: ['42%', '70%'],
      center: ['40%', '52%'],
      avoidLabelOverlap: true,
      label: { color: '#e9fbff', formatter: '{b}\n{c} 台' },
      itemStyle: { borderColor: '#061525', borderWidth: 2 },
      data: dashboard.value?.room_distribution ?? [],
    },
  ],
}))

const modelOption = computed<EChartsOption>(() => ({
  tooltip: { trigger: 'item' as const },
  series: [
    {
      type: 'pie',
      roseType: 'area',
      radius: ['16%', '72%'],
      center: ['50%', '54%'],
      label: { color: '#e9fbff', formatter: '{b}\n{c}' },
      itemStyle: { borderColor: '#061525', borderWidth: 2 },
      data: dashboard.value?.model_distribution ?? [],
    },
  ],
}))

const networkOption = computed<EChartsOption>(() => ({
  tooltip,
  legend: { top: 2, right: 8, textStyle: { color: '#d9f8ff' } },
  grid: { top: 34, right: 16, bottom: 26, left: 42 },
  xAxis: { type: 'category', ...axisStyle },
  yAxis: { type: 'value', ...axisStyle },
  series: dashboard.value
    ? [
        lineSeries(dashboard.value.network.inbound, '入站', '#6b8cff'),
        lineSeries(dashboard.value.network.outbound, '出站', '#9fe870'),
      ]
    : [],
}))

const diskTopOption = computed<EChartsOption>(() => {
  const rows = dashboard.value?.disk_top ?? []
  return {
    tooltip,
    legend: { top: 2, right: 8, textStyle: { color: '#d9f8ff' } },
    grid: { top: 34, right: 28, bottom: 24, left: 54 },
    xAxis: { type: 'value', ...axisStyle },
    yAxis: {
      type: 'category',
      data: rows.map((item) => item.hostid),
      axisLabel: { color: '#e7fbff' },
      axisLine: { lineStyle: { color: 'rgba(126, 231, 255, 0.28)' } },
    },
    series: [
      {
        name: '读',
        type: 'bar',
        data: rows.map((item) => item.read),
        itemStyle: { color: '#16d9ef' },
        barWidth: 8,
      },
      {
        name: '写',
        type: 'bar',
        data: rows.map((item) => item.write),
        itemStyle: { color: '#ff9138' },
        barWidth: 8,
      },
    ],
  }
})

const healthOption = computed<EChartsOption>(() => ({
  series: [
    {
      type: 'gauge',
      startAngle: 210,
      endAngle: -30,
      min: 0,
      max: 100,
      radius: '92%',
      progress: { show: true, width: 14, itemStyle: { color: '#30e780' } },
      axisLine: { lineStyle: { width: 14, color: [[1, 'rgba(126,231,255,0.18)']] } },
      axisTick: { distance: -22, lineStyle: { color: 'rgba(226,247,255,0.32)' } },
      splitLine: { distance: -26, length: 10, lineStyle: { color: 'rgba(226,247,255,0.5)' } },
      axisLabel: { color: '#9bd9e8', distance: -8, fontSize: 10 },
      pointer: { icon: 'path://M2,0 L-2,0 L0,-92 Z', length: '62%', itemStyle: { color: '#28f0a2' } },
      detail: {
        valueAnimation: true,
        color: '#39f38b',
        fontSize: 38,
        offsetCenter: [0, '34%'],
        formatter: '{value} 分',
      },
      data: [{ value: dashboard.value?.overview.health_score ?? 0 }],
    },
  ],
}))

const riskBars = computed(() => dashboard.value?.risk_ranking ?? [])
const hostMatrix = computed(() => dashboard.value?.host_matrix ?? [])
const alerts = computed(() => dashboard.value?.alerts ?? [])
const overview = computed(() => dashboard.value?.overview)

onMounted(() => {
  loadDashboard()
  timer = window.setInterval(() => {
    now.value = new Date()
  }, 1000)
})

onUnmounted(() => {
  if (timer) window.clearInterval(timer)
})
</script>

<template>
  <main class="dashboard">
    <header class="topbar">
      <div class="brand">
        <div class="brand__mark">
          <LayoutDashboard :size="26" />
        </div>
        <div>
          <h1>DC OpsInsight · 智维数据中心运行大屏</h1>
          <p>基于真实采集数据的 NOC 运行态势监控平台</p>
        </div>
      </div>
      <time class="clock">{{ now.toLocaleString('zh-CN', { hour12: false }) }}</time>
      <div class="top-stats" v-if="overview">
        <StatPill label="主机总数" :value="overview.host_total" tone="cyan" />
        <StatPill label="在线" :value="overview.online_hosts" tone="green" />
        <StatPill label="指标" :value="overview.metric_total" tone="violet" />
        <StatPill label="告警" :value="overview.alert_total" tone="rose" />
        <StatPill label="健康" :value="overview.health_score" tone="green" />
      </div>
    </header>

    <section v-if="loading" class="state-screen">正在加载数据中心运行数据...</section>
    <section v-else-if="error" class="state-screen state-screen--error">{{ error }}</section>
    <section v-else-if="dashboard" class="screen-grid">
      <div class="column column--left">
        <PanelShell title="机房容量分布" subtitle="DC Distribution">
          <ChartBox :option="roomOption" />
        </PanelShell>
        <PanelShell title="硬件型号分布" subtitle="Server Models">
          <ChartBox :option="modelOption" />
        </PanelShell>
        <PanelShell title="主机风险排行 TOP10" subtitle="Risk Ranking">
          <div class="risk-list">
            <div v-for="item in riskBars" :key="item.hostid" class="risk-row">
              <span>{{ item.hostid }}</span>
              <div class="risk-meter"><i :style="{ width: `${item.risk}%` }" /></div>
              <strong>{{ item.risk.toFixed(1) }}</strong>
            </div>
          </div>
        </PanelShell>
      </div>

      <div class="column column--center">
        <PanelShell title="核心指标 7 日趋势" subtitle="CPU / Memory / Disk">
          <template #action>
            <span class="data-tag">Latest {{ overview?.latest_time }}</span>
          </template>
          <ChartBox :option="trendOption" />
        </PanelShell>
        <div class="center-bottom">
          <PanelShell title="今日健康仪表盘" subtitle="Health Gauge">
            <ChartBox :option="healthOption" />
          </PanelShell>
          <PanelShell title="主机健康矩阵" subtitle="20 Hosts · 4x5">
            <div class="host-matrix">
              <div v-for="host in hostMatrix" :key="host.hostid" class="host-cell" :class="`host-cell--${host.status}`">
                <span>{{ host.hostid.replace('host', 'H') }}</span>
                <strong>{{ host.score }}</strong>
              </div>
            </div>
          </PanelShell>
        </div>
      </div>

      <div class="column column--right">
        <PanelShell title="网络流量 24H" subtitle="Net I/O Stacked">
          <ChartBox :option="networkOption" />
        </PanelShell>
        <PanelShell title="磁盘读写 TOP10" subtitle="Disk I/O · MB/s">
          <ChartBox :option="diskTopOption" />
        </PanelShell>
        <PanelShell title="实时告警滚动" subtitle="Live Alarm Stream">
          <div class="alert-stream">
            <article v-for="alert in alerts" :key="`${alert.hostid}-${alert.time}-${alert.message}`" :class="`alert-item alert-item--${alert.level}`">
              <span>{{ alert.time }}</span>
              <strong>{{ alert.hostid }}</strong>
              <p>{{ alert.room }} {{ alert.message }}</p>
            </article>
          </div>
        </PanelShell>
      </div>
    </section>

    <footer class="status-bar">
      <span><Server :size="14" /> 主机资产</span>
      <span><Database :size="14" /> MySQL 数据仓储</span>
      <span><Activity :size="14" /> 指标汇总</span>
      <span><HardDrive :size="14" /> 磁盘监控</span>
      <span><Wifi :size="14" /> 网络吞吐</span>
      <span><Gauge :size="14" /> 健康评分</span>
      <span><AlertTriangle :size="14" /> 阈值告警</span>
    </footer>
  </main>
</template>
