# 小程序考勤 API（`/wxApi/v1/attendance`）

> 版本：v1  
> 状态：已实现，待联调  
> 归属模块：`ioedream-attendance`  
> 上位规范：`ioedream-mini/docs/小程序API规范.md`  
> 身份前提：人事员工 + 小程序角色（`emp_employee_role`）+ Bearer Token  
> 来源对照：原 `XcxApi.java` / `/xcx/attendance/*`（兼容层，不再作为新接口标准）

---

## 1. 通用约定

### 1.1 Base Path

```text
/wxApi/v1/attendance
```

客户端 `baseUrl` 示例：`http://{host}:8080` 或网关 `https://域名/prod-api`  
完整 URL = `baseUrl + /wxApi/v1/attendance/...`

### 1.2 统一响应

```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {}
}
```

失败时 `data` 可为 `null`，**必须有可读 `msg`**（与上位规范 §5.1 一致）。

| code | 含义 | 小程序处理 |
|------|------|------------|
| 200 | 成功 | 使用 `data` |
| 400 | 参数错误 | toast `msg` |
| 401 | 未登录 / Token 失效 | 清 Token，跳转登录 |
| 403 | 无权限（未分配角色或菜单不足） | toast `msg` |
| 426 | 客户端需升级 | 弹窗引导升级 |
| 601 | 业务可预期失败 | toast `msg` |
| 500 | 系统异常 | 通用错误提示 |

### 1.3 鉴权与身份（所有 GET / POST 通用）

考勤所有业务接口须**同时**满足：

1. Header 带 `Authorization: Bearer {token}`（规范 §6.1，**必填**）  
2. Query（GET）或 Body（POST）带 `employeeId`（本模块**必填**，见 §1.3.3）  

**权限权威来源仍是 Token**；`employeeId` 为显式身份参数，须与 Token 内 `employeeId` 一致，用于联调、日志与防误传。

#### 1.3.1 请求头（每个接口相同）

| Header | 必填 | 说明 |
|--------|------|------|
| `Authorization` | 是 | `Bearer {token}`，登录接口返回 |
| `Content-Type` | POST/PUT 是 | `application/json` |
| `X-Client-Platform` | 建议 | 固定 `wechat` |
| `X-Client-Version` | 建议 | 小程序版本号，用于强更 |

#### 1.3.2 标准请求示例

**GET**（`employeeId` 放 Query）：

```http
GET /wxApi/v1/attendance/calendar?employeeId=1000&year=2026&month=8 HTTP/1.1
Host: example.com
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
X-Client-Platform: wechat
X-Client-Version: 1.0.0
```

**POST**（`employeeId` 放 Body）：

```http
POST /wxApi/v1/attendance/apply HTTP/1.1
Host: example.com
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
X-Client-Platform: wechat

{
  "employeeId": 1000,
  "applicationType": "leave",
  "flowCode": "ticket_tpl_3",
  "leaveTypeId": 11,
  "startDatetime": "2026-08-06 09:00:00",
  "endDatetime": "2026-08-06 18:00:00"
}
```

#### 1.3.3 公共参数 `employeeId`（本模块强制）

| 字段 | 类型 | 传递位置 | 必填 | 说明 |
|------|------|----------|------|------|
| employeeId | long | GET → Query；POST → Body | **是** | 当前登录员工 ID，须与 Token 内 `employeeId` 一致 |

校验规则：

| 情况 | 处理 |
|------|------|
| 无 Token | `401` |
| 未传 `employeeId` | `400`，`msg`：「员工ID不能为空」 |
| `employeeId` ≠ Token 内值 | `403`，`msg`：「身份与登录用户不一致」 |
| 一致 | 以 Token 身份执行业务；请求中的 `employeeId` 仅用于校验与日志 |

> **禁止**仅用 Body/Query 的 `employeeId`、不带 Token 访问。  
> **禁止**用 `pin` 替代 `employeeId` 作为请求必填身份字段（`pin` 仅可在响应中回显）。

下文各接口参数表均包含 `employeeId`；未单独列出者仍适用本节。

#### 1.3.4 后台权限判定流程

```text
1. 拦截器校验 Authorization → 解析 LoginUser
2. tokenEmployeeId = loginUser.getEmployeeId()   // 权威
3. 读取请求 employeeId，与 tokenEmployeeId 比对
4. roles/perms = emp_employee_role → 小程序菜单权限
5. 业务数据按 tokenEmployeeId 过滤（日历/统计/打卡/假期/我的申请）
6. scope=approve：工作流待办 + 审批权限，不信任客户端传入的他人 ID
```

无小程序角色或员工停用：返回 `601`，如「该员工未分配小程序角色，请联系管理员」。

Java 侧约定：

```java
Long tokenEmployeeId = SecurityUtils.getLoginUser().getEmployeeId();
assertEmployeeIdMatch(request.getEmployeeId(), tokenEmployeeId); // 不一致抛 403
// 业务查询使用 tokenEmployeeId，不用仅凭 request.getEmployeeId()
```

#### 1.3.5 与旧 `/xcx` 接口的差异

| 旧 XcxApi | 本 v1 |
|-----------|--------|
| 每个接口传 `pin` 当身份 | Token + 必填 `employeeId` |
| 可无 Token | 必须 Bearer Token |
| 无角色权限 | 小程序角色菜单鉴权 |

---

### 1.4 时间格式

```text
yyyy-MM-dd HH:mm:ss
```

日期：`yyyy-MM-dd`；月份：`yyyy-MM`

### 1.5 申请类型枚举

**推荐**使用 `applicationType`（与 PC、`att_flow_binding`、`att_application_type` 字典一致）；`typeName` 为旧小程序数字码，仅兼容。

| applicationType | 中文 | typeName（兼容） | flow_category 示例 |
|-----------------|------|------------------|-------------------|
| `leave` | 请假 | `2` | `110`（下挂假类 111+） |
| `supplement` | 补卡/补签 | `1` | `112` |
| `business_trip` | 出差 | `4` | `114` |
| `outside` | 外出 | `5` | `113` |
| `shift_swap` | 调班 | — | `115` |
| `official_outing` | 公出 | — | `116` |
| `compensatory_leave` | 调休 | — | `117` |
| `overtime` | 加班 | `3` | `118` |

> 小程序**不再**从 PC「异常管理」`LeaveType` 拉类型；可选申请项以 **4.7 申请类型列表**（`att_flow_binding` + 已发布 `flow_definition`）为准。

### 1.6 审批状态（对外）

| 对外 status | 含义 | 后端 status |
|-------------|------|-------------|
| `pending` / `待审批` | 已提交待审 | `submitted` |
| `approved` / `已通过` | 已通过 | `approved` |
| `rejected` / `已拒绝` | 已拒绝 | `rejected` |
| `cancelled` / `已撤销` | 已撤销 | `cancelled` |

列表筛选建议优先使用英文码（`pending`），中文标签仅作展示兼容。

### 1.7 列表类型（scope）

| scope | 含义 | 说明 |
|-------|------|------|
| `mine` | 我的申请 | 默认；按当前员工 `employeeId` 查询 |
| `approve` | 我的审批 | 需具备审批类小程序角色/权限；数据来自工作流待办，**不是** `approver_id = userId` |

---

## 2. 接口总览

| 序号 | Method | Path | 说明 | 鉴权 | 公共参数 |
|------|--------|------|------|------|----------|
| 1 | GET | `/wxApi/v1/attendance/calendar` | 考勤日历 | 是 | Query：`employeeId` |
| 2 | GET | `/wxApi/v1/attendance/stats` | 考勤统计 | 是 | Query：`employeeId` |
| 3 | GET | `/wxApi/v1/attendance/sign/config` | 签到配置 | 是 | Query：`employeeId` |
| 4 | POST | `/wxApi/v1/attendance/sign/in` | 执行打卡 | 是 | Body：`employeeId` |
| 5 | GET | `/wxApi/v1/attendance/sign/records` | 打卡记录（可按日） | 是 | Query：`employeeId`、可选 `date` |
| 6 | GET | `/wxApi/v1/attendance/vacation` | 假期结余 | 是 | Query：`employeeId` |
| 7 | GET | `/wxApi/v1/attendance/apply/types` | 可申请类型（工作流模板） | 是 | Query：`employeeId` |
| 8 | GET | `/wxApi/v1/attendance/patch/count` | 当月补签次数 | 是 | Query：`employeeId` |
| 9 | POST | `/wxApi/v1/attendance/apply` | **统一提交**（补签/请假/加班等） | 是 | Body：`employeeId` |
| 10 | GET | `/wxApi/v1/attendance/apply/list` | 申请列表 | 是 | Query：`employeeId` |
| 11 | GET | `/wxApi/v1/attendance/apply/{id}` | 申请详情 | 是 | Query：`employeeId` |
| 12 | POST | `/wxApi/v1/attendance/apply/{id}/cancel` | 撤销申请 | 是 | Body：`employeeId` |
| 13 | POST | `/wxApi/v1/attendance/apply/{id}/approve` | 审批通过 | 是 | Body：`employeeId` |
| 14 | POST | `/wxApi/v1/attendance/apply/{id}/reject` | 审批拒绝 | 是 | Body：`employeeId` |

> 所有接口另须 Header：`Authorization: Bearer {token}`（§1.3.1）。  
> 序号 1–6、8–10：由原 `XcxApi` 迁移。序号 7：工作流可申请类型。序号 9：**唯一**提交入口（原 `patch-submit` / `apply-submit` 均归并）。序号 11–14：审批闭环。

---

## 3. 路径对照（旧 → 新）

| 旧路径（`/xcx` 或无版本扁平） | v1 标准路径 |
|------------------------------|-------------|
| `GET /xcx/attendance/calendar/` | `GET /wxApi/v1/attendance/calendar` |
| `GET /xcx/attendance/stats/` | `GET /wxApi/v1/attendance/stats` |
| `GET /xcx/attendance/signConfig/` | `GET /wxApi/v1/attendance/sign/config` |
| `POST /xcx/attendance/signIn/` | `POST /wxApi/v1/attendance/sign/in` |
| `GET /xcx/attendance/signRecords/` | `GET /wxApi/v1/attendance/sign/records` |
| `GET /xcx/attendance/vacation/` | `GET /wxApi/v1/attendance/vacation` |
| （原文档无） | `GET /wxApi/v1/attendance/apply/types` |
| `GET /wxApi/v1/attendance/exception/types`（草案旧路径） | `GET /wxApi/v1/attendance/apply/types`（Compat 别名，不再演进） |
| `POST /xcx/attendance/patch-submit/` | `POST /wxApi/v1/attendance/apply`（`applicationType=supplement`） |
| `POST /wxApi/v1/attendance/patch`（草案旧路径） | `POST /wxApi/v1/attendance/apply`（Compat 别名，不再演进） |
| `GET /xcx/attendance/patch-count/` | `GET /wxApi/v1/attendance/patch/count` |
| `POST /xcx/attendance/apply-submit/` | `POST /wxApi/v1/attendance/apply` |
| `GET /xcx/attendance/apply-list/` | `GET /wxApi/v1/attendance/apply/list` |

兼容策略：

1. `/xcx/attendance/**`、`/wxApi/attendance/**` 可作为 Compat，内部转调 v1 Service。  
2. Compat **不再扩展新字段/新动作**；演进只发生在 `/wxApi/v1/attendance/**`。  
3. Compat 若仍收 `pin`，须同时带 Token + `employeeId`，且与 Token 一致，否则 `403`。

---

## 4. 接口明细

### 4.1 考勤日历

**GET** `/wxApi/v1/attendance/calendar`

#### Query

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| year | int | 是 | 年份 |
| month | int | 是 | 月份 1–12 |

#### Response `data`

```json
{
  "calendarDays": [
    {
      "day": "6",
      "date": "2026-08-06",
      "dateStr": "08-06",
      "currentMonth": true,
      "isToday": false,
      "status": "normal",
      "shiftName": "早班",
      "periodName": null,
      "record": {
        "signIn": "09:00:00",
        "signOut": "18:00:00",
        "status": "normal"
      },
      "exceptions": [
        {
          "typeName": "2",
          "content": "年假"
        }
      ]
    }
  ]
}
```

| 字段 | 说明 |
|------|------|
| status | 当日考勤状态，如 `normal` / `late` / `early` / `absent` / `weekend` / `holiday` / `none` 等（与出勤结果表一致） |
| shiftName | 当日班次名称；优先取考勤结果，无结果时取排班冗余字段；无排班则为 `null` |
| periodName | 当日时段名称；仅排班指定了 `period_id` 时返回，否则 `null`。前端展示建议：优先 `shiftName`，为空再用 `periodName` |
| exceptions[].typeName | 见 1.5 |
| exceptions[].content | 展示文案（请假类型名或申请类型中文） |

---

### 4.2 考勤统计

**GET** `/wxApi/v1/attendance/stats`

#### Query

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| year | int | 是 | 年份 |
| month | int | 是 | 月份 1–12 |

#### Response `data`

```json
{
  "should": "176",
  "actual": "168",
  "valid": "160",
  "late": "30",
  "lateCount": "2",
  "early": "15",
  "earlyCount": "1",
  "absent": "0",
  "lackCard": "1",
  "otUsual": "8",
  "otRest": "0",
  "otHoliday": "0",
  "leave": "1",
  "out": "2",
  "trip": "1",
  "signCount": "0"
}
```

| 字段 | 口径（拟定） |
|------|----------------|
| should / actual / valid | 小时（字符串，便于展示） |
| late / early | 分钟累计 |
| lateCount / earlyCount / lackCard / signCount | 次数 |
| absent | 旷工天数 |
| otUsual / otRest / otHoliday | 加班小时 |
| leave | 请假天数（建议按已通过请假时长折算，不再仅用申请次数） |
| out / trip | 外出/出差次数（已通过） |

> 口径若与现网报表不一致，以实现阶段与产品确认后写死到本文档「变更记录」。

---

### 4.3 签到配置

**GET** `/wxApi/v1/attendance/sign/config`

按**当前登录员工**解析可用打卡点（考勤档案/规则/授权点），不是全库第一个启用点。

#### Query

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |

#### Response `data`

```json
{
  "signAddress": {
    "pointId": 12,
    "pointName": "总部大门",
    "latitude": 31.2304,
    "longitude": 121.4737,
    "validRange": 300,
    "tencentMapKey": "YOUR_TENCENT_MAP_KEY"
  },
  "points": [
    {
      "pointId": 12,
      "pointName": "总部大门",
      "latitude": 31.2304,
      "longitude": 121.4737,
      "validRange": 300
    }
  ]
}
```

| 字段 | 说明 |
|------|------|
| signAddress | 默认/主打卡点（兼容旧结构） |
| points | 员工可用打卡点列表（多点场景） |
| pointId / pointName | **相对旧接口新增** |
| validRange | 有效半径（米） |
| tencentMapKey | 地图 Key（可来自系统配置） |

---

### 4.4 执行打卡

**POST** `/wxApi/v1/attendance/sign/in`

#### Body（JSON）

```json
{
  "employeeId": 1000,
  "latitude": 31.2304,
  "longitude": 121.4737,
  "address": "上海市浦东新区xxx",
  "pointId": 12,
  "accuracy": 25.5
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| latitude | number | 是 | 纬度 |
| longitude | number | 是 | 经度 |
| address | string | 否 | 逆地理地址 |
| pointId | long | 否 | 打卡点；不传则按最近可用点匹配 |
| accuracy | number | 否 | GPS 精度（米） |

服务端：

1. 校验 Token 与 Body `employeeId` 一致。  
2. 校验点是否在 `validRange` 内，否则 `601`。  
3. 按班次/当日已有记录判定上班或下班。  
4. 写入打卡记录（含定位信息）。

#### Response `data`

```json
{
  "type": "signIn",
  "time": "2026-08-06 09:00:00",
  "address": "上海市浦东新区xxx",
  "pin": "10001",
  "pointId": 12,
  "clockType": "check_in"
}
```

| type | 含义 |
|------|------|
| `signIn` | 上班打卡 |
| `signOut` | 下班打卡 |

---

### 4.5 打卡记录

**GET** `/wxApi/v1/attendance/sign/records`

#### Query

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| date | string | 否 | 查询日期 `yyyy-MM-dd`；不传则查当天 |

#### Response `data`

```json
{
  "list": [
    {
      "type": "signIn",
      "time": "2026-08-06 09:00:00",
      "address": "上海市浦东新区xxx",
      "pin": "10001",
      "pointId": 12,
      "clockType": "check_in"
    }
  ],
  "total": 1
}
```

---

### 4.6 假期结余

**GET** `/wxApi/v1/attendance/vacation`

#### Query

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| leaveTypeId | long | 否 | 指定假期类型；不传返回汇总 + 分项 |

#### Response `data`

```json
{
  "total": "10",
  "approvedDay": "1",
  "useDay": "3",
  "lessDay": "6",
  "timeUnitName": "天",
  "items": [
    {
      "leaveTypeId": 1,
      "leaveTypeName": "年假",
      "total": "10",
      "useDay": "3",
      "approvedDay": "1",
      "lessDay": "6",
      "timeUnitName": "天"
    }
  ]
}
```

| 字段 | 说明 |
|------|------|
| total / useDay / lessDay | 汇总（兼容旧字段） |
| approvedDay | **待审批占用天数**（命名沿用旧接口，语义为 pending 占用） |
| items | **新增**：分假期类型结余 |

---

### 4.7 申请类型列表（工作流模板）

**GET** `/wxApi/v1/attendance/apply/types`  
Compat：`GET /wxApi/v1/attendance/exception/types`（内部转调本接口，不再演进）

需要登录：`Authorization: Bearer {token}`

#### 请假假类数据来源（方案 B）

```text
已发布请假流程模板（ticket_template，表单 form_code = att_leave）
  → ticket_template_leave_type 勾选的假类（leave_types，启用且 status=1）
  → 同一假类多模板时取 template.id 最大且已发布
  → 子项共用主表单 att_leave
未勾选的假类不出现。
尚无任何「请假模板勾选假类」时，回退旧 att_flow_binding（按假类展开）。
补卡/加班等非请假类型仍走 att_flow_binding。
```

禁止小程序直接调 PC `/leave/type/tree` 或 `/flowBinding`。

#### Query

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 须与 Token 内员工 ID 一致 |
| applicationType | string | 否 | 只拉请假时传 `leave` |
| tree | boolean | 否 | 默认 `true`：请假聚合成父级「请假」+ 假类子项；`false` 扁平列表（每条假类一条） |

只查请假：`GET /wxApi/v1/attendance/apply/types?employeeId=1000&applicationType=leave`

#### Response `data`（tree=true，请假）

```json
{
  "list": [
    {
      "applicationType": "leave",
      "applicationTypeLabel": "请假",
      "typeName": "2",
      "categoryId": "110",
      "categoryName": "请假",
      "formCode": "att_leave",
      "flowCode": "ticket_tpl_5",
      "flowName": "请假",
      "flowVersion": "1",
      "definitionId": 10020,
      "formCustom": "N",
      "formPath": "attendance/application/approve",
      "formFields": [
        { "field": "pin", "label": "工号", "type": "text", "required": true, "readonly": true },
        { "field": "name", "label": "姓名", "type": "text", "required": true, "readonly": true },
        { "field": "leaveTypeId", "label": "请假类型", "type": "select", "required": true },
        { "field": "startDatetime", "label": "开始时间", "type": "datetime", "required": true },
        { "field": "endDatetime", "label": "结束时间", "type": "datetime", "required": true },
        { "field": "applyReason", "label": "申请原因", "type": "textarea", "required": true },
        { "field": "attachments", "label": "附件", "type": "file", "required": false }
      ],
      "children": [
        {
          "bindingId": 12,
          "applicationType": "leave",
          "applicationTypeLabel": "请假",
          "typeName": "2",
          "leaveTypeId": 11,
          "leaveTypeName": "年假",
          "flowCode": "ticket_tpl_5",
          "flowName": "请假",
          "flowVersion": "1",
          "definitionId": 10020,
          "categoryId": "110",
          "categoryName": "请假",
          "formCode": "att_leave",
          "formFields": [],
          "children": []
        }
      ]
    }
  ]
}
```

父节点「请假」承载统一主表单：`formCode=att_leave`，`formFields` 在这一层。假类子项只提供可选类型（`leaveTypeId` / `leaveTypeName` / `flowCode`），`formFields` 为空。

#### 请假相关字段

| 字段 | 类型 | 说明 |
|------|------|------|
| leaveTypeId | long | **子项必带**。提交请假必须回传此值；也可填父级表单里的 `leaveTypeId` 字段 |
| leaveTypeName | string | 假类名称（年假/病假等） |
| flowCode | string | 父级与子项均为该假类绑定的已发布流程，一般为 `ticket_tpl_*` |
| definitionId | long | 已发布 `flow_definition.id`（会随重新发布变化，绑定不以它为准） |
| formCode | string | 统一为 `att_leave`，不再按假类拆 `att_leave_annual` |
| formFields | array | **只在父级「请假」下发**。含 `leaveTypeId` 选择；选项范围即 `children` 中的假类 |
| bindingId | long | 旧 `att_flow_binding.id`，有则回传；统一模板下可能为空，此时靠 `leaveTypeId` |
| children | array | 仅父级「请假」有值，表示该流程勾选的假类 |

#### formFields（父级「请假」）

| field | type | required | 说明 |
|-------|------|----------|------|
| pin | text | 是 | 只读，登录工号填充 |
| name | text | 是 | 只读，登录姓名填充 |
| leaveTypeId | select | 是 | 请假类型；选项取自 `children`（`leaveTypeId` / `leaveTypeName`） |
| startDatetime | datetime | 是 | 开始时间 `yyyy-MM-dd HH:mm:ss` |
| endDatetime | datetime | 是 | 结束时间 |
| applyReason | textarea | 是 | 申请原因 |
| attachments | file | 否 | 附件 |

`tree=false` 时无父节点，每条假类仍带同一套 `att_leave` 的 `formFields`（含 `leaveTypeId`）。

---

### 4.7.1 假期结余（按假类）

**GET** `/wxApi/v1/attendance/vacation`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前员工 |
| leaveTypeId | long | 否 | 指定假类；不传返回汇总 + `items` 分项 |

`items[].leaveTypeId` / `leaveTypeName` 与申请类型子项的假类 ID 对应，选年假后可带 `leaveTypeId` 查结余。

### 4.8 当月补签次数

**GET** `/wxApi/v1/attendance/patch/count`

#### Query

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| month | string | 是 | `yyyy-MM` |

#### Response `data`

```json
{
  "count": 2,
  "limit": 3
}
```

| 字段 | 说明 |
|------|------|
| count | 当月已补签次数（含待审+已通过，口径以实现确认） |
| limit | **建议新增**：当月上限；无限制可返回 `null` 或不返回 |

---

### 4.9 统一提交申请（唯一入口）

**POST** `/wxApi/v1/attendance/apply`

补签、请假、加班、出差、外出、调班、公出、调休等**全部**经本接口提交；原 `patch-submit`、`apply-submit` 及草案路径 `POST .../patch` 均归并于此。

流程：

1. 调 **4.7** 取类型树；请假用**父级「请假」**的 `formFields` / `flowCode`，`leaveTypeId` 取自表单字段或假类子项  
2. 按父级表单字段组装 Body  
3. 请假校验：`leaveTypeId` 必填；该假类必须已绑定将要启动的已发布请假流程；若传 `flowCode` 必须与解析结果一致 → 启动工作流

#### Body（JSON）示例 — 请假（点年假）

```json
{
  "employeeId": 1000,
  "applicationType": "leave",
  "leaveTypeId": 11,
  "leaveTypeName": "年假",
  "flowCode": "ticket_tpl_5",
  "bindingId": 12,
  "startDatetime": "2026-08-06 09:00:00",
  "endDatetime": "2026-08-06 18:00:00",
  "applyReason": "个人事务",
  "attachments": "",
  "isUrgent": 0
}
```

请假服务端会：

1. 用 `leaveTypeId` 解析流程（`ticket_template_leave_type` → 已发布 `ticket_tpl_*`）  
2. 校验该假类已绑定该流程；未绑定返回业务失败（如「该假类未绑定当前请假流程，无法申请」）  
3. 若 Body 带了 `flowCode`，必须与解析出的流程编码一致  
4. 写入 `exception_application.leave_type_id`，流程变量带 `leaveTypeId`

`leaveTypeId` 可从子项直接带；若只传了旧 `bindingId` 且未传 `leaveTypeId`，会尝试从 `att_flow_binding` 补假类。统一请假模板下请始终传 `leaveTypeId`。

#### Body（JSON）示例 — 补卡

```json
{
  "employeeId": 1000,
  "applicationType": "supplement",
  "bindingId": 3,
  "flowCode": "ticket_tpl_2",
  "clockDatetime": "2026-08-06 09:00:00",
  "clockType": "check_in",
  "applyReason": "忘记打卡",
  "attachments": ""
}
```

#### 公共字段

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| applicationType | string | 是 | 申请类型（§1.5）；**主判别字段** |
| flowCode | string | 是 | 来自 4.7；须为已发布流程 |
| bindingId | long | 建议 | 来自 4.7；用于校验绑定关系 |
| applyReason | string | 条件 | 申请原因；多数类型必填 |
| attachments | string | 否 | 附件 URL 或约定 JSON |
| isUrgent | int | 否 | 加急：`0`/`1` |

#### 兼容字段（逐步废弃）

| 字段 | 说明 |
|------|------|
| typeName | 旧数字码 `1`–`5`；与 `applicationType` 二选一，优先 `applicationType` |
| typeCode | 同 `applicationType` 的旧命名，优先 `applicationType` |
| remark | 同 `applyReason` |
| signTime | 补卡时同 `clockDatetime` |

#### 按类型的条件字段

| applicationType | 必填字段 | 可选字段 |
|-----------------|----------|----------|
| `leave` | `leaveTypeId`, `startDatetime`, `endDatetime` | `leaveTypeName`（名称兜底） |
| `supplement` | `clockDatetime`, `clockType` | — |
| `overtime` | `startDatetime`, `endDatetime` | `canConvertComp`（0/1） |
| `business_trip` | `startDatetime`, `endDatetime` | `destination` |
| `outside` / `official_outing` / `compensatory_leave` | `startDatetime`, `endDatetime` | — |
| `shift_swap` | `swapDetail`（object） | 结构同 PC 调班表单 |

`clockType`：`check_in`（上班）/ `check_out`（下班）。

#### Response `data`

```json
{
  "id": 1002,
  "applicationNo": "EXC202608060002",
  "flowCode": "ticket_tpl_3",
  "status": "submitted"
}
```

提交后进入工作流（与 PC 端异常申请、`ExceptionApplicationServiceImpl` 一致）。

---

### 4.10 申请列表

**GET** `/wxApi/v1/attendance/apply/list`

#### Query

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| scope | string | 否 | `mine`（默认）/ `approve`；兼容：`我的申请` / `我的审批` |
| status | string | 否 | `pending` / `approved` / `rejected` / `cancelled`（兼容中文） |
| typeName | string | 否 | `1`–`5` |
| page | int | 否 | 页码，默认 `1`（规范 §2.2） |
| pageSize | int | 否 | 每页条数，默认 `20` |

> 旧参数名 `type` 表示列表范围时，映射为 `scope`；新客户端请用 `scope`，避免与 `typeName` 混淆。

#### Response `data`

```json
{
  "list": [
    {
      "id": 1001,
      "applicationNo": "EXC202608060001",
      "typeName": "2",
      "typeLabel": "请假",
      "leaveTypeId": 1,
      "leaveTypeName": "年假",
      "startTime": "2026-08-06 09:00:00",
      "endTime": "2026-08-06 18:00:00",
      "remark": "个人事务",
      "status": "pending",
      "statusLabel": "待审批",
      "applyTime": "2026-08-05 14:30:00",
      "employeeName": "张三",
      "pin": "10001",
      "rejectReason": "",
      "canApprove": false,
      "canCancel": true
    }
  ],
  "total": 1
}
```

| 字段 | 相对旧接口 | 说明 |
|------|------------|------|
| applicationNo | 新增 | 单号 |
| leaveTypeId / leaveTypeName | 新增 | 假期/加班类型 |
| status | 调整 | 建议英文码；`statusLabel` 中文 |
| employeeName / pin | 新增 | 审批视角需要 |
| rejectReason | 新增 | 拒绝原因 |
| canApprove / canCancel | 新增 | 前端按钮控制 |
| total | 新增 | 分页总数 |

`scope=approve`：只返回当前用户作为审批人的待办/已办（工作流），需具备审批相关小程序权限。

---

### 4.11 申请详情

**GET** `/wxApi/v1/attendance/apply/{id}`

#### Query

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |

#### Response `data`

在列表项基础上补充：`attachments`、`destination`、`clockType`、`approvalHistory`（如有）、`workflowInfo` 摘要等。

---

### 4.12 撤销申请

**POST** `/wxApi/v1/attendance/apply/{id}/cancel`

仅申请人本人，且状态允许撤销。

#### Body

```json
{
  "employeeId": 1000,
  "remark": "计划变更"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| remark | string | 否 | 撤销原因 |

---

### 4.13 审批通过

**POST** `/wxApi/v1/attendance/apply/{id}/approve`

需审批权限；内部走工作流同意。

#### Body

```json
{
  "employeeId": 1000,
  "remark": "同意"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| remark | string | 否 | 审批意见 |

---

### 4.14 审批拒绝

**POST** `/wxApi/v1/attendance/apply/{id}/reject`

#### Body

```json
{
  "employeeId": 1000,
  "remark": "材料不足"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| employeeId | long | 是 | 当前登录员工 ID（§1.3.3） |
| remark | string | 是 | 拒绝原因 |

---

## 5. 权限与角色（与绑定模型对齐）

| 能力 | 建议权限标识（示例） | 典型角色 |
|------|----------------------|----------|
| 查看本人日历/统计/假期 | `mini:att:view` | `mini:employee` |
| 打卡 | `mini:att:sign` | `mini:employee` |
| 提交申请/补签 | `mini:att:apply` | `mini:employee` |
| 我的审批列表/通过/拒绝 | `mini:att:approve` | `mini:manager` / `mini:admin` |

具体 `perms` 以管理端小程序菜单配置为准；文档中的标识为实现占位，落地时与菜单字典对齐。

---

## 6. 相对旧 `XcxApi` 的字段变更摘要

| 变更类型 | 内容 |
|----------|------|
| 身份 | 必填 `Authorization` + 必填 `employeeId`（GET→Query，POST→Body）；`pin` 不再作为请求身份字段 |
| 路径 | 见第 3 节；资源分层（`sign/config`、`apply/list`）符合上位规范 §2 |
| 响应 msg | 成功统一「操作成功」（上位规范 §5.1） |
| 分页 | `page` + `pageSize`（上位规范 §2.2），不用 `pageNum` |
| 打卡 | Body 增加 lat/lng/address/pointId |
| 申请 | **单一** `POST .../apply`；`applicationType` + `flowCode` + `bindingId`；字段名对齐 PC（`startDatetime` 等） |
| 新增 | `apply/types`（工作流模板聚合）；详情/撤销/审批接口纳入 v1 |

---

## 7. 后端实现归属

| 层 | 约定 |
|----|------|
| Controller | `com.ioedream.attendance.controller.wx.v1.*` → `@RequestMapping(WxApiConstants.V1 + "/attendance")` |
| DTO | `WxAttXxxRequest`（上位规范 §8.3） |
| VO | `WxAttXxxVo` / `WxAttXxxResultVo` |
| Service | `IWxAttXxxService`；复用考勤业务与 `ExceptionApplication` 工作流 |
| 身份校验 | 公共拦截器解析 Token + `assertEmployeeIdMatch(request, loginUser)` |
| Compat | `XcxAttendanceController`（`/xcx/attendance`）`@Deprecated`，转调 v1 Service |

---

## 8. 规范符合性自检（对照 `小程序API规范.md`）

| 检查项 | 状态 |
|--------|------|
| 路径 `/wxApi/v1/attendance/...` | ✅ |
| 模块 `attendance` 已登记 | ✅ |
| 新路径无尾斜杠 | ✅ |
| 响应 `{code,msg,data}`，成功 msg「操作成功」 | ✅ |
| 业务失败码 400/401/403/601 | ✅ |
| Header `Authorization` 必填 | ✅ |
| 身份主体 `emp_employee` / `employeeId` | ✅ |
| 不直接调 PC `/attendance`、`/leave/type`、`/flowBinding` | ✅ |
| 列表分页 `page`/`pageSize` | ✅ |
| 本模块额外约定：每接口必填 `employeeId` | ✅（严于规范，须与 Token 一致） |

---

## 9. 联调检查清单

- [ ] 每个 GET 带 Query `employeeId` + Bearer Token  
- [ ] 每个 POST 带 Body `employeeId` + Bearer Token  
- [ ] `employeeId` 与 Token 不一致返回 `403`；未传返回 `400`  
- [ ] `apply/types` 请假树：父级「请假」+ 勾选假类子项，`formCode=att_leave`；未勾选假类不出现  
- [ ] 请假树：父级「请假」带 `formCode=att_leave` 与 `formFields`（含 `leaveTypeId`）；子项只带 `leaveTypeId`/`flowCode`，`formFields` 为空  
- [ ] `POST .../apply` 请假必须带 `leaveTypeId`；`flowCode` 与解析结果一致且假类已绑定该流程  
- [ ] 补卡提交 `applicationType=supplement`，不再单独调 `POST .../patch`  
- [ ] 未分配小程序角色返回 `601/403`  
- [ ] 打卡超出范围返回可读 `msg`（`601`）  
- [ ] `scope=approve` 待办与审批走工作流  
- [ ] 旧 `/xcx/attendance/*` 兼容层转调 v1，不单独演进  

---

## 10. 变更记录

| 日期 | 说明 |
|------|------|
| 2026-08-30 | 初版草案：按 `/wxApi/v1/attendance` 重拟 |
| 2026-08-30 | 增补 `exception/types`；申请字段与异常类型对齐 |
| 2026-08-30 | 强制每接口 `employeeId`；对齐上位规范（msg、分页、DTO 命名）；纳入审批闭环接口 |
| 2026-08-30 | 合并提交为单一 `POST .../apply`；类型列表改为 `apply/types`（工作流 `att_flow_binding` + `flow_definition`） |
| 2026-08-30 | 后端落地：`WxAttV1Controller` + Service；打卡返回 `pointId`/`clockType`；假期 `items`；补签 `limit` |
| 2026-09-04 | `resolveFlowCode` / `apply/types` 优先按 form_code 关联流程模板 `ticket_tpl_*`，无模板时回退 `att_flow_binding` |
| 2026-09-09 | 请假统一主表单 `att_leave`：`apply/types` 按模板勾选假类出树；提交必须带 `leaveTypeId` 且校验已绑定该流程 |
| 2026-09-09 | `apply/types` 的 `formFields` 挂在父级「请假」，假类子项不再带表单字段 |
