# 微信小程序 API 规范（`/wxApi`）

> 适用范围：`ioe/xcx`（Vue 3 + Vite 小程序）↔ `ioedream-cloud-starter`（单体）或网关转发的小程序后端。  
> 旧工程 `ioe/Wp_Xcx` 只作业务对照，新客户端以本文档和 `ioe/xcx` 为准。  
> 目标：统一**路径前缀、版本、模块划分、响应码、鉴权**，避免考勤 / 访客 / 人事 / 消息各自发明一套 URL。

---

## 1. 总原则

1. **小程序业务接口一律挂在 `/wxApi` 下**，不得直接调用管理端 `/system`、`/emp`、`/attendance` 等 PC 接口。
2. **新接口必须带版本号**；旧扁平路径仅作兼容，禁止继续新增。
3. **身份主体是人事员工（`emp_employee`）或访客**，不是 `sys_user`（管理端账号）。
4. **所有接口统一响应信封** `{ code, msg, data }`；业务失败不得默认打成 `500`。
5. **模块前缀固定登记**（见第 3 节）；未登记模块不得私自占用路径。

---

## 2. URL 结构（前缀规范）

### 2.1 标准形态（新接口必须遵守）

```text
/wxApi/{version}/{module}/{resource}[/{action}]
```

| 段 | 说明 | 示例 |
|----|------|------|
| `/wxApi` | 全局固定前缀，大小写敏感，**禁止**写成 `/wxapi`、`/WxApi` | — |
| `{version}` | API 版本：`v1`、`v2`… | `v1` |
| `{module}` | 业务模块前缀（见登记表） | `auth`、`attendance`、`guest` |
| `{resource}` | 资源名，名词、小写、短横线可选 | `login`、`apply`、`sign` |
| `{action}` | 可选；子动作或 ID | `submit`、`{id}` |

**推荐示例：**

```text
POST   /wxApi/v1/auth/login
GET    /wxApi/v1/auth/profile
POST   /wxApi/v1/auth/logout
GET    /wxApi/v1/attendance/calendar
POST   /wxApi/v1/attendance/sign/in
GET    /wxApi/v1/guest/approval/list
POST   /wxApi/v1/guest/invite/cancel
GET    /wxApi/v1/msg/todo
```

### 2.2 路径书写约定

| 规则 | 要求 |
|------|------|
| 大小写 | 全小写 |
| 分隔 | 多词用短横线 `-`，不用驼峰（`apply-list`，不用 `applyList`） |
| 尾斜杠 | **新接口不加尾斜杠**；兼容旧接口可同时映射带/不带 |
| 动词 | 优先 HTTP Method 表达（GET 查 / POST 写）；路径里少用 `getXxx`、`doXxx` |
| 查询参数 | 过滤、分页用 query：`?page=1&pageSize=20&status=pending` |
| 路径参数 | 资源 ID 放 path：`/wxApi/v1/guest/approval/{id}` |

### 2.3 禁止的路径形态（新代码）

```text
❌ /wxApi/staff-login/                    （无版本、无模块）
❌ /wxApi/attendance/apply-submit/        （无版本；动作堆在一段里且带尾斜杠）
❌ /wxApi/msg/getTodoMsg/                 （无版本；RPC 风格 getXxx）
❌ /login、/getInfo                       （管理端接口，小程序勿用）
❌ /prod-api/wxApi/...                    （baseUrl 已含网关前缀时不要重复；见第 7 节）
```

### 2.4 兼容层（仅存量）

当前 `bz` 小程序仍在使用扁平旧路径，后端可保留 **Compat Controller**，但必须遵守：

1. 仅映射已有客户端调用，**不再扩展新 action**。
2. 类上注明 `@Deprecated` 或注释「兼容 bz，新端请走 `/wxApi/v1/...`」。
3. 内部实现复用 v1 Service，避免两套业务逻辑。

| 旧路径（兼容） | 建议归并到 |
|----------------|------------|
| `POST /wxApi/staff-login/` | `POST /wxApi/v1/auth/login` |
| `GET /wxApi/staff-info/` | `GET /wxApi/v1/auth/profile` |
| `POST /wxApi/staff-logout/` | `POST /wxApi/v1/auth/logout` |
| `POST /wxApi/staff-change-password/` | `POST /wxApi/v1/auth/password` |
| `/wxApi/attendance/*` | `/wxApi/v1/attendance/*` |
| `/wxApi/guest/*` | `/wxApi/v1/guest/*` |
| `/wxApi/msg/*` | `/wxApi/v1/msg/*` |

---

## 3. 模块前缀登记表（Module Registry）

新增模块前，先在本表登记，再写 Controller。

| 模块前缀 `{module}` | 中文 | 负责域 | 后端建议归属 |
|---------------------|------|--------|--------------|
| `auth` | 认证与个人资料 | 登录、登出、绑定、个人信息、改密 | `ioedream-mini` |
| `attendance` | 考勤 | 打卡、假期、补卡、审批、日历、统计 | `ioedream-attendance`（对外 Controller 挂 `/wxApi/v1/attendance`） |
| `guest` | 访客 | 预约、邀约、审批、来访记录、食堂 | `ioedream-visitor` 或对应访客模块 |
| `msg` | 消息 | 待办、提醒、通知、公告、已读 | 消息模块 |
| `access` | 门禁（预留） | 门禁通行记录、远程开门等 | `ioedream-access` |
| `emp` | 人事只读（预留） | 通讯录、组织树（只读） | `ioedream-emp` |
| `common` | 公共（预留） | 字典、上传、协议文案 | `ioedream-mini` / system |

**规则：**

- 一个业务域只用一个 `{module}`，不要出现 `/wxApi/v1/att/` 与 `/wxApi/v1/attendance/` 并存。
- 跨模块编排放在调用方或 `mini` 聚合层，**不要**发明 `/wxApi/v1/biz/` 大杂烩前缀。
- 管理端配置（如小程序 AppId、版本强更规则）走 **PC 管理接口**（如 `/mini/...`），**不**挂在 `/wxApi`。

---

## 4. 版本策略

| 项 | 约定 |
|----|------|
| 当前默认版本 | `v1` |
| 版本位置 | **路径中** `/wxApi/v1/...`（主方式） |
| 客户端头 | 建议携带 `X-Client-Version`（小程序版本号）、`X-Client-Platform: wechat` |
| 强更 | 不满足最低版本时返回 `code=426`，提示升级（已有拦截器能力） |
| 破坏性变更 | 开 `v2`，`v1` 保留至少一个发布周期再下线 |
| 兼容旧路径 | 无版本号路径视为「隐式 v0」，仅兼容，不演进 |

常量参考：`com.ioedream.mini.constant.WxApiConstants`（`API_PREFIX`、`V1`、`V2`）。

---

## 5. 统一响应规范

### 5.1 信封

```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {}
}
```

- 成功：`code === 200`，业务数据放在 `data`。
- 失败：`data` 可为 `null`；**必须有可读 `msg`**。
- 列表建议：`data: { list, total }` 或项目内已统一的分页结构；模块内保持一致。

登录成功示例：

```json
{
  "code": 200,
  "msg": null,
  "data": {
    "token": "……",
    "user": {
      "id": 1000,
      "pin": "1",
      "name": "张三",
      "localname": "张三",
      "deptname": "总部",
      "deptnumber": "",
      "mobile": "",
      "hiredday": "2024-01-01",
      "card": ""
    }
  }
}
```

### 5.2 业务码（`code`）

| code | 含义 | 使用场景 | 小程序处理 |
|------|------|----------|------------|
| `200` | 成功 | — | 使用 `data` |
| `400` | 参数错误 | 缺参、格式错误 | toast `msg` |
| `401` | 未认证 / token 失效 | 未登录、过期 | 清 token，跳转登录 |
| `403` | 无权限 | 角色/菜单不足 | toast `msg` |
| `404` | 资源不存在 | 可选 | toast `msg` |
| `426` | 客户端需升级 | 版本拦截 | 弹窗引导升级 |
| `601` | 业务可预期失败 | 工号密码错、未分配角色、状态不允许 | **toast `msg`**（不要显示「500」） |
| `500` | 系统异常 | 仅未捕获异常、基础设施故障 | toast 通用错误或 `msg`，可上报 |

**强制要求：**

- `ServiceException` 表示业务失败时，**必须带业务码**（推荐 `601` 或 `400`），禁止依赖默认 `AjaxResult.error(msg)` → `500`。
- 示例：`throw new ServiceException("工号或密码错误", 601);`

### 5.3 HTTP 状态码

- 常规业务接口：HTTP 始终 `200`，用 body 里的 `code` 表达结果（与现有若依风格一致）。
- 例外：强更可用 HTTP `426`（与现网拦截器一致）。

---

## 6. 鉴权与安全

### 6.1 Header

| Header | 必填 | 说明 |
|--------|------|------|
| `Authorization` | 业务接口必填 | `Bearer {token}` |
| `X-Client-Version` | 建议 | 小程序版本，用于强更与路由 |
| `X-Client-Platform` | 建议 | 固定 `wechat` |
| `Content-Type` | POST/PUT | `application/json` |

### 6.2 白名单（无需 token）

仅登记必要入口，例如：

```text
POST /wxApi/v1/auth/login
POST /wxApi/v1/auth/bootstrap
POST /wxApi/v1/auth/bindPhone
POST /wxApi/v1/auth/bindEmployee
POST /wxApi/staff-login/          （兼容）
（访客公开预约等：按业务单独加白并评审）
```

白名单配置位置：`WebMvcConfig.excludeUrls`（及网关若拆分时的同等配置）。

### 6.3 Token 身份

- Token 内主体：`employeeId`（员工）或访客身份标识。
- `username` 可存工号 `emp_no`，便于 `staff-info` 类兼容接口。
- 权限：来自员工小程序角色（`emp_employee_role` → `sys_role`），不是管理端角色菜单全集。

### 6.4 密码与敏感信息

- 登录失败文案可统一「工号或密码错误」，避免枚举账号是否存在。
- 响应中禁止回传密码、sessionKey、完整证件号等敏感字段。

---

## 7. 客户端 `baseUrl` 约定

| 环境 | `config.baseUrl` 示例 | 说明 |
|------|----------------------|------|
| 本地直连单体 | `http://{局域网IP}:8080` | 后端 `server.port=8080`，**不要**用 `8000` |
| 经 Nginx / 网关 | `https://域名/prod-api` | 最终请求 = `baseUrl + '/wxApi/v1/...'` |
| 路径拼接 | `baseUrl + '/wxApi/...'` | **禁止**在业务 url 里再写一遍 host |

开发注意：

1. 改 `ioe/xcx/src/config.js`，不要改编译产物 `dist/` 或 `unpackage/` 里的文件。
2. 微信开发者工具勾选「不校验合法域名」（仅开发）。
3. 前端对非 200：优先展示 `res.data.msg`，**禁止**把 `reject('500')` 直接当用户文案。

---

## 8. 后端实现约定

### 8.1 Controller 包与映射

```text
com.ioedream.mini.web.v1.auth.*          → /wxApi/v1/auth
com.ioedream.mini.web.compat.*           → 旧路径兼容
各业务模块 *.web.wx.v1.*                 → /wxApi/v1/{module}
```

示例：

```java
@RestController
@RequestMapping(WxApiConstants.V1 + "/auth")
public class WxAuthV1Controller { ... }
```

### 8.2 返回类型

- 统一 `R<T>` 或 `AjaxResult`，字段均为 `code/msg/data`，二选一后模块内保持一致。
- 推荐小程序对外统一 `R<T>`；异常处理器对 `/wxApi/**` 输出同等结构。

### 8.3 命名

| 层级 | 约定 |
|------|------|
| Controller 方法 | `login`、`profile`、`submitApply` |
| DTO | `WxXxxRequest` |
| VO | `WxXxxVo` / `WxXxxResultVo` |
| Service | `IWxXxxService` |

---

## 9. 与 `bz` 存量接口对照（现状）

以下为小程序源码中已出现的路径，作为兼容清单（完整实现按业务排期）：

**认证（旧）**

- `POST /wxApi/staff-login/`
- `GET /wxApi/staff-info/`
- `POST /wxApi/staff-logout/`
- `POST /wxApi/staff-change-password/`

**考勤（旧，无版本）**

- `/wxApi/attendance/calendar|stats|signConfig|signIn|signRecords|vacation|apply-list|apply-submit|patch-count|patch-submit/`

**访客（旧）**

- `/wxApi/guest/submit|together-submit|host-list|approval-*|dining-hall|order-meal|invite-*|visit-record/`

**消息（旧，RPC 风格）**

- `/wxApi/msg/statisticalMsgCount|getTodoMsg|getWarnMsg|.../`

新开发一律按第 2、3 节落到 `/wxApi/v1/{module}/...`，旧路径只做桥接。

---

## 10. 评审检查清单（加新接口时）

- [ ] 路径是否为 `/wxApi/v{n}/{已登记module}/...`？
- [ ] 是否避免了无版本扁平路径与 `getXxx` RPC 风格？
- [ ] 成功/失败是否都是 `{code,msg,data}`？
- [ ] 业务失败是否使用 `601/400` 而非默认 `500`？
- [ ] 是否需要登录？白名单是否已登记？
- [ ] 身份是否按员工/访客处理，而非 `sys_user`？
- [ ] 小程序端 url 是否只写 path、`baseUrl` 是否指向正确端口/网关？
- [ ] 若仅为兼容旧客户端，是否复用了 v1 Service？

---

## 11. 修订记录

| 日期 | 说明 |
|------|------|
| 2026-08-29 | 初版：前缀、模块登记、版本、响应码、鉴权、兼容策略 |
| 2026-08-29 | 登录落地：`/wxApi/v1/auth/login|profile|logout`，业务码 601 |

---

## 12. 登录接口落地说明（auth）

### 12.1 标准接口

| Method | Path | 鉴权 | 说明 |
|--------|------|------|------|
| POST | `/wxApi/v1/auth/login` | 否 | 统一登录：`loginType=staff` 工号密码；`loginType=wechat` 微信 code |
| GET | `/wxApi/v1/auth/profile` | 是 | 当前员工个人信息（工号/姓名/部门/卡号等） |
| POST | `/wxApi/v1/auth/logout` | 是 | 退出 |
| GET | `/wxApi/v1/auth/session` | 是 | 角色/权限/菜单 |
| GET | `/wxApi/v1/auth/bootstrap` | 否 | 版本与 API 基路径 |

### 12.2 员工登录请求 / 响应

```http
POST /wxApi/v1/auth/login
Content-Type: application/json

{
  "loginType": "staff",
  "username": "1",
  "password": "123456",
  "wxCode": "微信wx.login的code，可选"
}
```

成功：

```json
{
  "code": 200,
  "data": {
    "token": "...",
    "mustChangePassword": true,
    "user": {
      "id": 1000,
      "pin": "1",
      "name": "张三",
      "localname": "张三",
      "deptname": "总部",
      "deptnumber": "",
      "mobile": "",
      "hiredday": "",
      "card": ""
    }
  }
}
```

- 密码字段：`emp_employee.mini_login_pwd`（BCrypt），默认明文 `123456`
- `mustChangePassword=true`：`mini_pwd_changed=0`（新建或管理端重置后），小程序须跳转改密页
- 改密：`POST /wxApi/v1/auth/password`，body `{ oldPassword, newPassword }`；**新密码禁止为 123456**

业务失败（示例：工号密码错、未分配小程序角色）：

```json
{ "code": 601, "msg": "工号或密码错误", "data": null }
```

### 12.3 兼容旧路径（勿再扩展）

| 旧 | 新 |
|----|----|
| POST `/wxApi/staff-login/` | POST `/wxApi/v1/auth/login` + `loginType=staff` |
| GET `/wxApi/staff-info/` | GET `/wxApi/v1/auth/profile` |
| POST `/wxApi/staff-logout/` | POST `/wxApi/v1/auth/logout` |
| POST `/wxApi/staff-change-password/` | POST `/wxApi/v1/auth/password` |

### 12.4 密码与角色前置条件

1. 员工 `status=0`（在职）
2. 密码：仅 `mini_login_pwd`（与设备管控密码、`sys_user` 无关）
3. 已在 `emp_employee_role` 分配小程序角色
4. 管理端可「重置为123456」→ `mini_pwd_changed=0`
---

## 附录：快速对照


```text
正确（新）：  POST http://192.168.x.x:8080/wxApi/v1/auth/login
兼容（旧）：  POST http://192.168.x.x:8080/wxApi/staff-login/
错误：        POST http://192.168.x.x:8000/wxApi/staff-login/
错误：        POST http://192.168.x.x:8080/prod-api/wxApi/...（baseUrl 已含 prod-api 时）
```
