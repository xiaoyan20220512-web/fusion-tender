<script setup lang="ts">
import { Link, View } from '@element-plus/icons-vue'
import type { TenderItem } from '@/types/domain'

defineProps<{
  items: TenderItem[]
  loading?: boolean
}>()

const emit = defineEmits<{
  select: [item: TenderItem]
}>()
</script>

<template>
  <el-table :data="items" v-loading="loading" class="tender-table" row-key="id">
    <el-table-column label="公告信息" min-width="370">
      <template #default="{ row }">
        <button class="title-button" type="button" @click="emit('select', row)">
          {{ row.title }}
        </button>
        <div class="row-meta">
          <span>{{ row.region ?? '不限地区' }}</span>
          <span v-if="row.project_number" class="mono">{{ row.project_number }}</span>
        </div>
      </template>
    </el-table-column>
    <el-table-column prop="publish_date" label="发布时间" width="118" />
    <el-table-column label="项目金额" width="130" align="right">
      <template #default="{ row }">
        {{ row.amount === null ? '—' : `${row.amount.toLocaleString('zh-CN')} 元` }}
      </template>
    </el-table-column>
    <el-table-column label="来源" width="130">
      <template #default="{ row }">
        <el-tag type="info" effect="plain" size="small">{{ row.source_name }}</el-tag>
      </template>
    </el-table-column>
    <el-table-column label="附件" width="80" align="center">
      <template #default="{ row }">
        <span class="attachment-count">{{ row.attachment_urls.length }}</span>
      </template>
    </el-table-column>
    <el-table-column label="操作" width="142" align="right">
      <template #default="{ row }">
        <el-button link type="primary" :icon="View" @click="emit('select', row)">详情</el-button>
        <el-link :href="row.source_url" target="_blank" underline="never" type="primary">
          <el-icon><Link /></el-icon>
        </el-link>
      </template>
    </el-table-column>
  </el-table>
</template>

<style scoped lang="scss">
.tender-table {
  --el-table-header-bg-color: #f7f9fc;
  --el-table-border-color: #edf0f5;
  --el-table-row-hover-bg-color: #f8faff;
}

.title-button {
  display: block;
  max-width: 100%;
  overflow: hidden;
  padding: 0;
  border: 0;
  color: #283650;
  background: none;
  cursor: pointer;
  font-size: 13px;
  font-weight: 650;
  text-align: left;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.title-button:hover {
  color: #356df3;
}

.row-meta {
  display: flex;
  gap: 14px;
  margin-top: 7px;
  color: #9aa4b4;
  font-size: 10px;
}

.attachment-count {
  display: inline-grid;
  width: 24px;
  height: 24px;
  place-items: center;
  border-radius: 8px;
  color: #62718a;
  background: #f0f3f8;
  font-size: 11px;
}
</style>
