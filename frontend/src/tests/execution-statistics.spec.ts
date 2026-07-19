import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import ExecutionStatistics from '@/components/execution/ExecutionStatistics.vue'

describe('ExecutionStatistics', () => {
  it('renders backend-provided stage counts', () => {
    const wrapper = mount(ExecutionStatistics, {
      props: {
        statistics: {
          discovered_count: 12,
          date_filtered_count: 10,
          region_filtered_count: 9,
          topic_filtered_count: 7,
          filtered_count: 7,
          deduplicated_count: 4,
          final_count: 4,
        },
      },
    })

    expect(wrapper.text()).toContain('原始发现')
    expect(wrapper.text()).toContain('最终输出')
    expect(wrapper.findAll('.stat-card')).toHaveLength(5)
  })
})
