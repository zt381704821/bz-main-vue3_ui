<script setup>
import { onLaunch } from '@dcloudio/uni-app'
import { getToken } from '@/utils/auth'

onLaunch(() => {
  // #ifdef H5
  if (!getToken()) uni.reLaunch({ url: '/pages/login' })
  // #endif
})
</script>

<style lang="scss">
  @use '@/static/scss/index.scss' as *;
</style>
