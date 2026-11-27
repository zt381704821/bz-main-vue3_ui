import {
  getLoadingDepth,
  hideLoading,
  resetLoading,
  showLoading,
  withLoading
} from '@/utils/loading'

export { getLoadingDepth, hideLoading, resetLoading, showLoading, withLoading }

export function useLoading() {
  return {
    getLoadingDepth,
    hideLoading,
    resetLoading,
    showLoading,
    withLoading
  }
}
