<script setup lang="ts">
import { MagicStick, Right } from '@element-plus/icons-vue'

defineProps<{
  loading?: boolean
}>()

const model = defineModel<string>({ required: true })
const emit = defineEmits<{
  parse: []
}>()

const examples = [
  '最近1个月安徽省服务器招标信息都有哪些',
  '2026年3月份上海充电桩招标信息都有哪些',
  '最近3个月上海充电桩招标信息，每天9:00汇总发送给我',
]

function chooseExample(example: string) {
  model.value = example
}
</script>

<template>
  <div class="query-panel">
    <div class="query-glow"></div>
    <div class="query-copy">
      <div class="query-kicker"><MagicStick /> 自然语言驱动</div>
      <h2>描述你想寻找的招投标信息</h2>
      <p>系统将识别主题、地区、时间范围与执行计划，你可以在执行前检查和修改。</p>
    </div>
    <div class="query-box">
      <el-input
        v-model="model"
        type="textarea"
        :rows="3"
        resize="none"
        maxlength="300"
        show-word-limit
        aria-label="自然语言查询"
        placeholder="例如：最近1个月安徽省服务器招标信息都有哪些"
        @keydown.ctrl.enter="emit('parse')"
      />
      <div class="query-actions">
        <span>Ctrl + Enter 快速解析</span>
        <el-button
          type="primary"
          size="large"
          :loading="loading"
          :disabled="!model.trim()"
          :icon="Right"
          @click="emit('parse')"
        >
          智能解析
        </el-button>
      </div>
    </div>
    <div class="examples">
      <span class="examples-label">试试这些</span>
      <button
        v-for="example in examples"
        :key="example"
        type="button"
        @click="chooseExample(example)"
      >
        {{ example }}
      </button>
    </div>
  </div>
</template>

<style scoped lang="scss">
.query-panel {
  position: relative;
  overflow: hidden;
  padding: 34px;
  border-radius: 20px;
  color: #fff;
  background:
    linear-gradient(112deg, rgb(12 28 57 / 96%), rgb(29 51 96 / 94%)),
    linear-gradient(135deg, #14264c, #3855aa);
  box-shadow: 0 20px 55px rgb(18 45 102 / 18%);
}

.query-glow {
  position: absolute;
  top: -130px;
  right: -50px;
  width: 430px;
  height: 430px;
  border-radius: 50%;
  background: radial-gradient(circle, rgb(92 132 255 / 38%), transparent 64%);
}

.query-copy,
.query-box,
.examples {
  position: relative;
}

.query-kicker {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #99b5ff;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 1px;
}

.query-kicker svg {
  width: 15px;
}

h2 {
  margin: 10px 0 8px;
  font-size: 27px;
  font-weight: 730;
  letter-spacing: -0.7px;
}

p {
  margin: 0;
  color: #aebbd2;
  font-size: 13px;
}

.query-box {
  margin-top: 24px;
  padding: 7px;
  border: 1px solid rgb(255 255 255 / 12%);
  border-radius: 15px;
  background: #fff;
  box-shadow: 0 16px 30px rgb(3 14 36 / 25%);
}

.query-box :deep(.el-textarea__inner) {
  min-height: 88px !important;
  padding: 15px 16px 8px;
  border: 0;
  box-shadow: none;
  color: #1b2943;
  font-size: 15px;
  line-height: 1.65;
}

.query-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 5px 5px 5px 12px;
  color: #9aa5b8;
  font-size: 11px;
}

.query-actions .el-button {
  min-width: 124px;
  border-radius: 10px;
}

.examples {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 18px;
}

.examples-label {
  margin-right: 3px;
  color: #7586a7;
  font-size: 11px;
}

.examples button {
  max-width: 270px;
  overflow: hidden;
  padding: 7px 10px;
  border: 1px solid rgb(255 255 255 / 10%);
  border-radius: 8px;
  color: #aab9d4;
  background: rgb(255 255 255 / 5%);
  cursor: pointer;
  font-size: 11px;
  text-overflow: ellipsis;
  white-space: nowrap;
  transition: 0.2s ease;
}

.examples button:hover {
  border-color: rgb(132 165 255 / 40%);
  color: #fff;
  background: rgb(83 122 230 / 16%);
}

@media (max-width: 700px) {
  .query-panel {
    padding: 24px 18px;
  }

  h2 {
    font-size: 23px;
  }

  .query-actions span {
    display: none;
  }

  .query-actions {
    justify-content: flex-end;
  }
}
</style>
