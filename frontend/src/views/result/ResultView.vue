<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Download, Files } from '@element-plus/icons-vue'
import { isMockEnabled } from '@/api/http'
import { downloadDocument } from '@/api/documents'
import ExecutionStatistics from '@/components/execution/ExecutionStatistics.vue'
import TenderDetailDrawer from '@/components/tender/TenderDetailDrawer.vue'
import TenderTable from '@/components/tender/TenderTable.vue'
import { useExecutionStore } from '@/stores/execution'
import { saveBlob } from '@/utils/download'
import type { GeneratedDocument, TenderItem } from '@/types/domain'

const route = useRoute()
const router = useRouter()
const store = useExecutionStore()
const { current, items, itemsPage, itemsPageSize, itemsTotal, documents, loading, error } =
  storeToRefs(store)
const selected = ref<TenderItem | null>(null)
const drawerVisible = ref(false)
const executionId = computed(() => String(route.params.executionId))

function showDetail(item: TenderItem) {
  selected.value = item
  drawerVisible.value = true
}

async function handleDownload(document: GeneratedDocument) {
  if (isMockEnabled) {
    ElMessage.info('Mock 模式只展示下载入口，请切换至真实 API 模式生成 Word 文件。')
    return
  }
  try {
    const blob = await downloadDocument(document.id)
    saveBlob(blob, document.filename)
  } catch (caught) {
    ElMessage.error(caught instanceof Error ? caught.message : '下载失败')
  }
}

async function handlePageChange(page: number) {
  try {
    await store.fetchItems(executionId.value, page)
  } catch {
    ElMessage.error('公告列表加载失败')
  }
}

onMounted(async () => {
  try {
    await store.fetchResult(executionId.value)
  } catch {
    ElMessage.error('查询结果加载失败')
  }
})
</script>

<template>
  <div class="page result-page">
    <header class="page-header">
      <div>
        <el-button link :icon="ArrowLeft" @click="router.push(`/executions/${executionId}`)">
          返回执行过程
        </el-button>
        <div class="eyebrow">Search Results</div>
        <h1 class="page-title">查询结果</h1>
        <p class="page-description">查看阶段统计、核心内容、原文证据和附件链接。</p>
      </div>
      <el-tag v-if="current" type="success" size="large" effect="light">
        {{ current.status === 'partial_success' ? '部分来源完成' : '执行完成' }}
      </el-tag>
    </header>

    <el-alert v-if="error" :title="error" type="error" show-icon :closable="false" />

    <template v-if="current">
      <section class="result-summary surface-card">
        <div>
          <span class="summary-label">原始查询</span>
          <h2>{{ current.original_query }}</h2>
          <div class="condition-row">
            <span v-for="keyword in current.intent_snapshot.keywords" :key="keyword">{{
              keyword
            }}</span>
            <span>{{ current.intent_snapshot.region ?? '不限地区' }}</span>
            <span
              >{{ current.intent_snapshot.start_date }} 至
              {{ current.intent_snapshot.end_date }}</span
            >
          </div>
        </div>
        <div class="result-total">
          <strong>{{ current.statistics.final_count }}</strong>
          <span>最终公告</span>
        </div>
      </section>

      <ExecutionStatistics :statistics="current.statistics" class="statistics" />

      <div class="result-layout">
        <el-card class="surface-card result-list" shadow="never">
          <template #header>
            <div class="card-header">
              <h2 class="section-title"><span class="title-index">1</span>公告列表</h2>
              <span>共 {{ current.statistics.final_count }} 条结果</span>
            </div>
          </template>
          <TenderTable :items="items" :loading="loading" @select="showDetail" />
          <div v-if="itemsTotal > itemsPageSize" class="pagination-row">
            <el-pagination
              background
              layout="prev, pager, next"
              :current-page="itemsPage"
              :page-size="itemsPageSize"
              :total="itemsTotal"
              @current-change="handlePageChange"
            />
          </div>
        </el-card>

        <aside>
          <el-card class="surface-card document-card" shadow="never">
            <div class="document-icon"><Files /></div>
            <h3>Word 汇总报告</h3>
            <p>
              {{
                isMockEnabled
                  ? 'Mock 模式不生成真实文件。'
                  : '后端已根据本次筛选结果生成可下载的 DOCX 报告。'
              }}
            </p>
            <div v-for="document in documents" :key="document.id" class="document-item">
              <div>
                <strong>{{ document.filename }}</strong>
                <span>{{ isMockEnabled ? '演示文档元信息' : '可下载的 Word 报告' }}</span>
              </div>
              <el-button type="primary" :icon="Download" @click="handleDownload(document)">
                下载
              </el-button>
            </div>
          </el-card>

          <el-card class="surface-card source-card" shadow="never">
            <h3>数据来源</h3>
            <div
              v-for="source in current.source_runs"
              :key="source.source_name"
              class="source-item"
            >
              <span>{{ source.source_name }}</span>
              <strong>{{ source.discovered_count }} 条</strong>
            </div>
          </el-card>
        </aside>
      </div>
    </template>

    <el-skeleton v-else :rows="8" animated class="surface-card loading-card" />
    <TenderDetailDrawer v-model="drawerVisible" :item="selected" />
  </div>
</template>

<style scoped lang="scss">
.result-page > .page-header .el-button.is-link {
  margin: 0 0 14px -2px;
  padding: 0;
}

.result-summary {
  display: grid;
  grid-template-columns: 1fr 120px;
  align-items: center;
  gap: 30px;
  padding: 26px 30px;
  background: linear-gradient(115deg, #fff, #f7faff);
}

.summary-label {
  color: #7182a0;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 1px;
  text-transform: uppercase;
}

.result-summary h2 {
  margin: 8px 0 12px;
  color: #1e2d47;
  font-size: 19px;
}

.condition-row {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.condition-row span {
  padding: 5px 8px;
  border: 1px solid #e1e7f1;
  border-radius: 7px;
  color: #66758b;
  background: #fff;
  font-size: 10px;
}

.result-total {
  padding-left: 26px;
  border-left: 1px solid #e1e7f0;
  text-align: center;
}

.result-total strong,
.result-total span {
  display: block;
}

.result-total strong {
  color: #356df3;
  font-size: 40px;
  letter-spacing: -2px;
}

.result-total span {
  color: #8794a8;
  font-size: 10px;
}

.statistics {
  margin-top: 16px;
}

.result-layout {
  display: grid;
  grid-template-columns: minmax(620px, 1fr) 310px;
  align-items: start;
  gap: 18px;
  margin-top: 18px;
}

.result-list :deep(.el-card__body) {
  padding: 0;
}

.pagination-row {
  display: flex;
  justify-content: flex-end;
  padding: 18px 20px;
  border-top: 1px solid #edf0f5;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-header > span {
  color: #909aac;
  font-size: 10px;
}

aside {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.document-icon {
  display: grid;
  width: 44px;
  height: 44px;
  place-items: center;
  border-radius: 13px;
  color: #356df3;
  background: #ecf2ff;
  font-size: 20px;
}

.document-card h3,
.source-card h3 {
  margin: 15px 0 7px;
  color: #2d3b53;
  font-size: 14px;
}

.document-card > :deep(.el-card__body) > p {
  margin: 0;
  color: #8a96a8;
  font-size: 11px;
  line-height: 1.65;
}

.document-item {
  display: flex;
  align-items: center;
  flex-direction: column;
  gap: 12px;
  margin-top: 18px;
  padding: 14px;
  border: 1px solid #e9edf3;
  border-radius: 10px;
  background: #fafbfd;
}

.document-item strong,
.document-item span {
  display: block;
}

.document-item strong {
  overflow-wrap: anywhere;
  color: #4b596f;
  font-size: 10px;
  line-height: 1.5;
}

.document-item span {
  margin-top: 3px;
  color: #a0a8b5;
  font-size: 9px;
}

.document-item .el-button {
  width: 100%;
}

.source-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 11px 0;
  border-bottom: 1px solid #eef1f5;
  color: #69778c;
  font-size: 11px;
}

.source-item:last-child {
  border: 0;
}

.source-item strong {
  color: #33435d;
}

.loading-card {
  padding: 30px;
}

@media (max-width: 1160px) {
  .result-layout {
    grid-template-columns: 1fr;
  }
}
</style>
