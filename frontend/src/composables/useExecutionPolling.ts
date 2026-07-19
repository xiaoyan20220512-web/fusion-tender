import { onBeforeUnmount, ref } from 'vue'
import { getExecution } from '@/api/executions'
import type { Execution } from '@/types/domain'

const terminalStatuses = new Set(['succeeded', 'partial_success', 'failed', 'cancelled'])

export function useExecutionPolling(intervalMs = 1_000) {
  const execution = ref<Execution | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  let timer: ReturnType<typeof setInterval> | null = null

  function stop() {
    if (timer) clearInterval(timer)
    timer = null
  }

  async function refresh(id: string) {
    try {
      execution.value = await getExecution(id)
      error.value = null
      if (terminalStatuses.has(execution.value.status)) stop()
    } catch (caught) {
      error.value = caught instanceof Error ? caught.message : '执行状态获取失败'
      stop()
    } finally {
      loading.value = false
    }
  }

  async function start(id: string) {
    stop()
    loading.value = true
    await refresh(id)
    if (!execution.value || terminalStatuses.has(execution.value.status)) return
    timer = setInterval(() => void refresh(id), intervalMs)
  }

  onBeforeUnmount(stop)

  return { execution, loading, error, start, stop, refresh }
}
