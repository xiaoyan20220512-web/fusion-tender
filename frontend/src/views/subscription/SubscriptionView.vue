<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Bell, CircleCheck, Plus, VideoPause } from '@element-plus/icons-vue'
import { isMockEnabled } from '@/api/http'
import SubscriptionForm from '@/components/subscription/SubscriptionForm.vue'
import SubscriptionTable from '@/components/subscription/SubscriptionTable.vue'
import { useSubscriptionStore } from '@/stores/subscription'
import type { SubscriptionCreate } from '@/types/domain'

const router = useRouter()
const store = useSubscriptionStore()
const { items, loading, activeCount, pausedCount } = storeToRefs(store)
const formVisible = ref(false)

async function handleCreate(payload: SubscriptionCreate) {
  try {
    await store.create(payload)
    formVisible.value = false
    ElMessage.success('订阅创建成功')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '订阅创建失败')
  }
}

async function handlePause(id: string) {
  await store.pause(id)
  ElMessage.success('订阅已暂停')
}

async function handleResume(id: string) {
  await store.resume(id)
  ElMessage.success('订阅已启用')
}

async function handleRun(id: string) {
  const execution = await store.runNow(id)
  ElMessage.success('已创建一次增量执行')
  await router.push(`/executions/${execution.id}`)
}

async function handleRemove(id: string) {
  await store.remove(id)
  ElMessage.success('订阅已删除')
}

onMounted(async () => {
  try {
    await store.fetchAll()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '订阅列表加载失败')
  }
})
</script>

<template>
  <div class="page subscription-page">
    <header class="page-header">
      <div>
        <div class="eyebrow">Subscriptions</div>
        <h1 class="page-title">订阅管理</h1>
        <p class="page-description">
          管理一次性、每日和每周任务，后续执行只输出该订阅尚未推送的公告。
        </p>
      </div>
      <el-button type="primary" size="large" :icon="Plus" @click="formVisible = true">
        新建订阅
      </el-button>
    </header>

    <div class="subscription-stats">
      <div class="subscription-stat">
        <span class="stat-icon blue"><Bell /></span>
        <div>
          <strong>{{ items.length }}</strong
          ><span>全部订阅</span>
        </div>
      </div>
      <div class="subscription-stat">
        <span class="stat-icon green"><CircleCheck /></span>
        <div>
          <strong>{{ activeCount }}</strong
          ><span>正在运行</span>
        </div>
      </div>
      <div class="subscription-stat">
        <span class="stat-icon orange"><VideoPause /></span>
        <div>
          <strong>{{ pausedCount }}</strong
          ><span>已暂停</span>
        </div>
      </div>
      <div class="increment-note">
        <span>增量策略</span>
        <strong>按订阅隔离去重</strong>
        <p>
          {{
            isMockEnabled
              ? 'Mock 模式仅演示交互，刷新后数据不会长期保存。'
              : '每个订阅维护独立历史快照，只输出新增或内容发生变化的公告。'
          }}
        </p>
      </div>
    </div>

    <el-card class="surface-card table-card" shadow="never">
      <template #header>
        <div class="table-header">
          <h2 class="section-title"><span class="title-index">1</span>订阅列表</h2>
          <span>时间均按 Asia/Shanghai 展示</span>
        </div>
      </template>
      <SubscriptionTable
        :items="items"
        :loading="loading"
        @pause="handlePause"
        @resume="handleResume"
        @run="handleRun"
        @remove="handleRemove"
      />
      <el-empty v-if="!loading && !items.length" description="还没有订阅，创建一个开始跟踪" />
    </el-card>

    <SubscriptionForm v-model="formVisible" @submit="handleCreate" />
  </div>
</template>

<style scoped lang="scss">
.subscription-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(140px, 0.65fr)) minmax(260px, 1.4fr);
  gap: 14px;
}

.subscription-stat,
.increment-note {
  min-height: 104px;
  border: 1px solid #e5eaf2;
  border-radius: 14px;
  background: #fff;
  box-shadow: 0 8px 28px rgb(30 54 93 / 4%);
}

.subscription-stat {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 20px;
}

.stat-icon {
  display: grid;
  width: 40px;
  height: 40px;
  place-items: center;
  border-radius: 12px;
}

.stat-icon svg {
  width: 17px;
}

.stat-icon.blue {
  color: #356df3;
  background: #ecf2ff;
}

.stat-icon.green {
  color: #1e9365;
  background: #eaf8f2;
}

.stat-icon.orange {
  color: #d17b26;
  background: #fff2e6;
}

.subscription-stat strong,
.subscription-stat span {
  display: block;
}

.subscription-stat strong {
  color: #22314b;
  font-size: 24px;
}

.subscription-stat div > span {
  color: #8794a8;
  font-size: 10px;
}

.increment-note {
  padding: 18px 20px;
  color: #fff;
  background: linear-gradient(120deg, #2d58c4, #4e6ed5);
}

.increment-note > span {
  color: #b7c8f5;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 1px;
  text-transform: uppercase;
}

.increment-note strong {
  display: block;
  margin-top: 5px;
  font-size: 14px;
}

.increment-note p {
  margin: 7px 0 0;
  color: #c6d2f2;
  font-size: 10px;
  line-height: 1.5;
}

.table-card {
  margin-top: 18px;
}

.table-card :deep(.el-card__body) {
  padding: 0;
}

.table-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.table-header > span {
  color: #8d99aa;
  font-size: 10px;
}

@media (max-width: 1100px) {
  .subscription-stats {
    grid-template-columns: repeat(3, 1fr);
  }

  .increment-note {
    grid-column: span 3;
  }
}
</style>
