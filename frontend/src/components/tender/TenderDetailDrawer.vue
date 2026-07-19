<script setup lang="ts">
import { computed } from 'vue'
import { Link } from '@element-plus/icons-vue'
import type { TenderItem } from '@/types/domain'

const props = defineProps<{
  item: TenderItem | null
}>()

const visible = defineModel<boolean>({ required: true })
const evidenceEntries = computed(() => Object.entries(props.item?.evidence ?? {}))

function formatAmount(value: number | null): string {
  return value === null ? '—' : `${value.toLocaleString('zh-CN')} 元`
}
</script>

<template>
  <el-drawer v-model="visible" size="520px" title="公告详情">
    <template v-if="item">
      <div v-if="item.source_name.includes('演示')" class="demo-label">演示数据</div>
      <h2>{{ item.title }}</h2>
      <div class="detail-meta">
        <span>{{ item.publish_date }}</span>
        <span>{{ item.source_name }}</span>
        <span>{{ item.region ?? '不限地区' }}</span>
      </div>
      <el-descriptions :column="1" border size="small">
        <el-descriptions-item label="项目编号">{{
          item.project_number ?? '—'
        }}</el-descriptions-item>
        <el-descriptions-item label="采购人">{{ item.purchaser ?? '—' }}</el-descriptions-item>
        <el-descriptions-item label="项目金额">{{ formatAmount(item.amount) }}</el-descriptions-item>
      </el-descriptions>
      <h3>核心内容</h3>
      <p class="summary">{{ item.summary }}</p>
      <h3>清洗后正文</h3>
      <p class="content">{{ item.content }}</p>
      <template v-if="evidenceEntries.length">
        <h3>字段证据</h3>
        <el-descriptions :column="1" border size="small">
          <el-descriptions-item v-for="[field, value] in evidenceEntries" :key="field" :label="field">
            {{ Array.isArray(value) ? value.join('；') : String(value) }}
          </el-descriptions-item>
        </el-descriptions>
      </template>
      <h3>附件链接</h3>
      <div v-if="item.attachment_urls.length" class="attachments">
        <el-link
          v-for="attachment in item.attachment_urls"
          :key="attachment.url"
          :href="attachment.url"
          target="_blank"
          type="primary"
          :icon="Link"
        >
          {{ attachment.name ?? attachment.url }}
        </el-link>
      </div>
      <el-empty v-else description="该演示公告没有附件" :image-size="64" />
      <el-link :href="item.source_url" target="_blank" type="primary" :icon="Link">
        查看原文链接
      </el-link>
    </template>
  </el-drawer>
</template>

<style scoped lang="scss">
.demo-label {
  display: inline-block;
  padding: 4px 8px;
  border-radius: 6px;
  color: #855e0b;
  background: #fff3cb;
  font-size: 10px;
  font-weight: 700;
}

h2 {
  margin: 14px 0 10px;
  color: #1d2b43;
  font-size: 20px;
  line-height: 1.55;
}

.detail-meta {
  display: flex;
  gap: 14px;
  margin-bottom: 22px;
  color: #8290a5;
  font-size: 11px;
}

h3 {
  margin: 24px 0 9px;
  color: #34435b;
  font-size: 13px;
}

.summary,
.content {
  margin: 0;
  color: #66758b;
  font-size: 13px;
  line-height: 1.85;
}

.summary {
  padding: 14px;
  border-left: 3px solid #487bf2;
  border-radius: 0 8px 8px 0;
  background: #f5f8ff;
}

.attachments {
  display: flex;
  align-items: flex-start;
  flex-direction: column;
  gap: 9px;
  margin-bottom: 18px;
}
</style>
