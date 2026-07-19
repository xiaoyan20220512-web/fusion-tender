import { mount } from '@vue/test-utils'
import ElementPlus from 'element-plus'
import { describe, expect, it } from 'vitest'
import QueryInput from '@/components/query/QueryInput.vue'

describe('QueryInput', () => {
  it('emits parse only from an enabled query action', async () => {
    const wrapper = mount(QueryInput, {
      props: { modelValue: '安徽服务器招标' },
      global: { plugins: [ElementPlus] },
    })

    const buttons = wrapper.findAll('button')
    const parseButton = buttons.find((button) => button.text().includes('智能解析'))
    expect(parseButton).toBeDefined()
    await parseButton?.trigger('click')
    expect(wrapper.emitted('parse')).toHaveLength(1)
  })
})
