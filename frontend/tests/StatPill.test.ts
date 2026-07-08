import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import StatPill from '../src/components/StatPill.vue'

describe('StatPill', () => {
  it('renders label and value', () => {
    const wrapper = mount(StatPill, {
      props: {
        label: '主机总数',
        value: 20,
        tone: 'cyan',
      },
    })

    expect(wrapper.text()).toContain('主机总数')
    expect(wrapper.text()).toContain('20')
    expect(wrapper.classes()).toContain('stat-pill--cyan')
  })
})
