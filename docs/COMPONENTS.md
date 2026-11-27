# 公共组件与 composables

公共组件使用 uni-app easycom 规则，无需在页面手工 import。

## app-nav-bar

统一页面导航栏。

```vue
<app-nav-bar title="申请详情" theme="white" />
```

Props：

- `title: String`
- `theme: 'brand' | 'white'`
- `showBack: Boolean`

Slots：`left`、`right`。事件：`back`。

## app-card

统一业务卡片容器。

```vue
<app-card title="申请记录" icon="calendar-check" @click="openDetail">
  ...
</app-card>
```

Props：

- `title: String`
- `padding: String`
- `flush: Boolean`
- `icon: String`
- `iconTone: 'brand' | 'muted' | 'white'`

Slot：默认内容、`extra`。事件：`click`。

## app-svg

统一引用 `static/icons/{tone}/{name}.svg`。

```vue
<app-svg name="camera" size="40rpx" tone="muted" />
```

禁止以 emoji、Unicode 字符或 iconfont 替代该组件。

## app-visitor-photo

访客照片选择、格式校验、压缩、Base64 转换、预览和删除。

```vue
<app-visitor-photo v-model="form.photoUrl" />
```

Props：

- `modelValue: String`
- `disabled: Boolean`
- `hint: String`
- `size: String`

事件：

- `update:modelValue`
- `change`，参数为 `{ dataUri, sizeKb }`

业务规则集中在 `utils/image-base64.js`，页面不得复制 `chooseImage + compressImage + readFile`。

## app-status-tag

访客预约、审批和登记状态的统一标签。

```vue
<app-status-tag domain="appointment" :value="item.appointmentStatus" />
<app-status-tag domain="register" :value="item.registerStatus" />
```

Props：

- `domain: 'appointment' | 'approval' | 'register'`
- `value: String | Number`
- `label: String`，可选覆盖默认文案

文案和语义色来自 `utils/visitor.js`，页面不得再定义 `st-normal` 等状态色。

## useLoading

文件：`composables/use-loading.js`。

```js
import { withLoading } from '@/composables/use-loading'

await withLoading(() => save(data), {
  title: '保存中...',
  mask: true
})
```

提供：

- `showLoading(options)`
- `hideLoading()`
- `withLoading(task, options)`
- `resetLoading()`
- `useLoading()`

## useAttendanceApproval

文件：`composables/use-attendance-approval.js`。

```js
const {
  promptApprove,
  promptReject
} = useAttendanceApproval({
  employeeId,
  onSuccess: loadList
})
```

统一处理确认弹窗、驳回原因必填、请求、Loading 和成功反馈。

## 新增公共能力的判断

满足任一条件时应抽取：

1. 两个及以上页面存在同一段行为或 UI；
2. 单块逻辑超过约 40 行，且可独立描述职责；
3. 涉及平台 API 生命周期、安全或错误处理，需要统一约束；
4. 修改一处时必须同步修改多个页面。

不要为了消除少量模板行创建只服务单页面、无清晰边界的组件。
