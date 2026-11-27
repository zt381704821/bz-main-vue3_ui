<template>
  <text class="app-status-tag" :class="statusTone">{{ displayLabel }}</text>
</template>

<script setup>
import { computed } from 'vue'
import {
  appointmentStatusLabel,
  approvalStatusLabel,
  registerStatusLabel,
  statusClass
} from '@/utils/visitor'

const props = defineProps({
  domain: {
    type: String,
    required: true,
    validator: (value) => ['appointment', 'approval', 'register'].includes(value)
  },
  value: { type: [String, Number], default: '' },
  label: { type: String, default: '' }
})

const labelResolvers = {
  appointment: appointmentStatusLabel,
  approval: approvalStatusLabel,
  register: registerStatusLabel
}

const displayLabel = computed(() => {
  if (props.label) return props.label
  return labelResolvers[props.domain](props.value)
})

const statusTone = computed(() => statusClass(props.domain, props.value))
</script>

<style scoped>
.app-status-tag {
  display: inline-flex;
  align-items: center;
  flex-shrink: 0;
  padding: 6rpx 18rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
  line-height: 1.4;
}

.st-normal {
  color: #22C55E;
  background: #E8F5E9;
}

.st-warn {
  color: #FF9800;
  background: #FFF3E0;
}

.st-danger {
  color: #FF5252;
  background: #FFEBEE;
}

.st-muted {
  color: #7A869A;
  background: #EEF1F5;
}
</style>
