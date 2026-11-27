/** Keep an older asynchronous result from replacing a newer request. */
export function createLatestRequest() {
  let current = 0
  return {
    begin() { current += 1; return current },
    isCurrent(id) { return id === current }
  }
}
