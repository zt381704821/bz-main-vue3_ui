# IOE uni-app 工程开发规范

本规范适用于 `ioe/xcx`。技术基线为 uni-app、Vue 3、Vite、Pinia，当前主要编译目标为微信小程序。

## 1. 目录与职责

```text
src/
├── api/             # 后端接口定义，不包含页面状态
├── components/      # easycom 公共组件，统一使用 app-* 命名
├── composables/     # 可复用的页面业务流程和组合式状态
├── pages/           # 页面编排、交互入口和页面专属样式
├── stores/          # Pinia 全局状态
├── utils/           # 无页面状态的工具、服务和业务映射
├── static/          # 图片、SVG、字体和全局样式
├── config.js        # 环境变量的类型收口与应用配置
├── pages.json       # 页面和 TabBar 唯一路由配置
└── manifest.json    # 各平台能力、权限和隐私声明
```

边界要求：

- 页面不得直接拼接后端基础地址，统一经过 `api/` 和 `utils/http.js`。
- 跨页面复用且包含响应式状态的逻辑放入 `composables/`。
- 无响应式状态的转换、校验和平台服务放入 `utils/`。
- 两个及以上页面出现相同行为，或单块逻辑超过约 40 行且职责独立时，应评估抽取组件或 composable。
- 组件不得直接依赖具体页面路由，跳转由页面通过事件处理。

## 2. 组件规范

- 公共组件目录和标签统一为 `components/app-{name}/app-{name}.vue`，依赖 easycom 自动注册。
- Props 必须声明类型和默认值；数据更新使用 `emit`，禁止直接修改 Props。
- 表单组件优先支持 `v-model`：`modelValue` + `update:modelValue`。
- 组件只维护自身视觉和交互，不在内部读取 Pinia，除非该组件明确是应用级容器。
- 图标统一使用 `app-svg`，禁止新增 emoji、Unicode 图标、iconfont 或页面内重复 SVG。
- 组件新增或行为变更必须同步维护 [COMPONENTS.md](./COMPONENTS.md)。

## 3. composable 与公共方法

- 文件名使用 `use-{domain}.js`，导出函数使用 `useDomain()`。
- composable 接收依赖和回调，不隐式访问页面变量。
- 异步动作必须返回 Promise，调用方可以等待完成并处理后续导航。
- 阻塞式操作统一使用 `composables/use-loading.js`；页面禁止直接调用 `uni.showLoading` 和 `uni.hideLoading`。
- 考勤审批统一使用 `useAttendanceApproval()`，不得在页面复制通过、驳回、校验和 Loading 流程。
- 访客照片统一使用 `app-visitor-photo` 和 `utils/image-base64.js`。

## 4. 请求与反馈契约

- `http()` 成功时 resolve `code === 200` 的响应体，失败时 reject。
- 接口业务错误和网络错误默认由 `http.js` 提示；页面 `catch` 不重复 Toast。
- 后台静默刷新使用 `silent: true`。
- 页面负责字段校验和成功提示。
- `employeeId` 只能使用后端员工数据库 ID，禁止以工号 `pin` 兜底。
- 分页列表读取 `response.data.list`；IOE 后端若返回 `TableDataInfo`，应在对应 API 层统一适配，禁止每个页面各自猜测。
- Token、密码、手机号、证件号、OpenID、经纬度和完整响应体不得写入生产日志。

## 5. Loading 生命周期

```js
import { withLoading } from '@/composables/use-loading'

const result = await withLoading(
  () => submitSomething(payload),
  { title: '提交中...', mask: true }
)
```

`use-loading` 使用引用计数并安全忽略孤立的关闭调用，用于避免并发操作和 Toast 切换造成 `hideLoading:fail`。新代码优先使用 `withLoading()`；只有跨回调 API 才分别使用 `showLoading()` / `hideLoading()`。

## 6. 环境配置

Vite 只暴露 `VITE_` 前缀变量：

```text
VITE_APP_BASE_URL=http://192.168.1.8:8080
VITE_APP_API_MODE=monolith
VITE_APP_VERSION=1.0.0
```

首次运行：

```bash
cp .env.example .env.development.local
cp .env.example .env.production.local
```

- `*.local` 不提交，用于开发者局域网地址和本地构建。
- `monolith` 直连单体，系统 Controller 使用短路径。
- `gateway` 经 Spring Cloud Gateway，系统接口使用 `/system` 前缀。
- 正式发布必须把 `VITE_APP_BASE_URL` 改为微信后台已配置的 HTTPS 合法域名，并开启域名校验。
- 密码、密钥、Token、AppSecret 禁止放入任何 `.env`、源码或文档。

## 7. 状态、缓存与路由

- 登录用户和 Token 由 `stores/user.js`、`utils/auth.js` 管理。
- 页面临时表单可使用明确命名的 Storage Key，并在提交或退出流程后清理。
- 页面必须注册在 `pages.json`；Tab 页面使用 `switchTab`，普通页面使用 `navigateTo`。
- 微信原生 `custom-tab-bar` 属于运行时入口，修改 Tab 时必须同步 `pages.json` 和 `custom-tab-bar/index.js`。

## 8. 编码和样式

- Vue 文件统一使用 `<script setup>`。
- 优先使用 `const`，仅重赋值时使用 `let`。
- 列表 `key` 使用业务主键；只有静态且不会增删重排的列表才允许索引。
- 事件指令统一使用 `@tap` 处理小程序点击，新代码不混用 `@click`。
- 设计 Token 和公共视觉遵循根目录 [DESIGN.md](../DESIGN.md)。
- 页面样式使用 scoped 和业务前缀；重复样式应进入组件，不新增 ColorUI 等全局 UI 样式库。

## 9. 质量门禁

```bash
npm run lint
npm run test:unit
npm run build:mp-weixin
```

提交前必须全部通过。单测优先覆盖：

- 状态和字典映射；
- 校验与数据转换；
- Loading、图片转换等公共服务；
- 修复过且容易回归的业务分支。

`dist/`、`node_modules/` 和 `*.local` 不提交。

## 10. 完成定义

功能完成必须同时满足：

- 页面、API、权限和路由契约对齐；
- 没有页面裸用 Loading API、敏感生产日志或重复错误 Toast；
- 可复用逻辑已进入组件、composable 或工具层；
- 新公共能力有测试和文档；
- 微信小程序构建通过，并在开发者工具完成核心路径回归；
- 产品名称统一为 IOE，不引入旧系统品牌和旧框架代码。
