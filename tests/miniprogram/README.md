# 小程序自动化测试（minium）

基于微信官方 [minium](https://minitest.weixin.qq.com/) 的 UI 自动化测试工程，一套脚本同时支持
**开发者工具模拟器** 与 **Android / iOS 真机**。

测试范围是**小程序前端行为**：页面渲染、路由跳转、表单校验、前端状态与本地缓存、Tab 切换、
自定义 tabBar 等。默认不校验后端返回结果，也不依赖数据库数据。

## 1. 目录结构

```text
tests/miniprogram/
├── cases/
│   ├── base_case.py              # 用例基类：导航、元素、断言、截图、版本兼容
│   ├── test_01_app_launch.py     # 启动与登录首页
│   ├── test_02_login_navigation.py   # 登录入口、返回、协议页
│   ├── test_03_staff_login_form.py   # 员工登录表单校验（需登录环境，默认 skip）
│   ├── test_04_visitor_booking_form.py  # 访客预约表单
│   ├── test_05_companion_flow.py # 同行人员新增（本地缓存）
│   ├── test_06_tabbar_workbench.py   # 消息 / 工作台 / 我的 / tabBar
│   └── staff_login_e2e.py        # 可选：真实登录冒烟（默认不执行）
├── configs/                      # 运行脚本生成的 minium 配置（不提交）
├── outputs/                      # 测试报告与截图（不提交）
├── run.py                        # 统一运行入口
├── html_report.py                # 单文件 HTML 报告生成器（离线可开）
├── suite.json                    # 用例集（默认执行全部 test_ 用例）
├── requirements.txt
├── REPORT-20261025.md            # 最近一次执行报告（结果、用例明细、复跑方式）
└── README.md
```

## 2. 环境准备

1. **Python 3.8+**（minium 官方要求）。
2. **微信开发者工具**（稳定版），并登录有该小程序开发权限的微信号。
   - 设置 → 安全设置 → 服务端口：开启。
   - 项目详情 → 本地设置 → 调试基础库 > 2.7.3。
3. **先编译小程序**（minium 运行的是编译产物，不是源码）：
   ```bash
   npm run dev:mp-weixin     # 产出 dist/dev/mp-weixin
   # 或
   npm run build:mp-weixin   # 产出 dist/build/mp-weixin
   ```
   产物目录下必须存在 `app.json`。
4. **安装 minium**：
   ```bash
   python -m pip install https://minitest.weixin.qq.com/minium/Python/dist/minium-latest.zip
   minitest -v
   ```

## 3. 运行

### 3.1 模拟器（开发者工具）

```bash
python tests/miniprogram/run.py --platform ide
```

脚本会自动：查找开发者工具 `cli.bat` → 生成 `configs/config.ide.json` → 调用 `minitest -s suite.json`
执行全部用例 → 生成 HTML 报告。

> 机器上有多个 Python 时，用目标解释器执行脚本即可（如
> `"D:\django_python39\Python3\python.exe" tests/miniprogram/run.py --platform ide`），
> 脚本会优先使用该解释器同目录 / `Scripts` 下的 `minitest.exe`。

只跑某个模块 / 某个用例：

```bash
python tests/miniprogram/run.py --platform ide --module cases.test_03_staff_login_form
python tests/miniprogram/run.py --platform ide --module cases.test_03_staff_login_form --case test_02_requires_agreement
```

项目根目录也提供了 npm 脚本：`npm run test:minium`（模拟器）、`npm run test:minium:serve`（执行后预览报告）、
`npm run test:minium:android`（真机，自动识别唯一设备）。

### 3.2 Android 真机

前置条件：

- 手机安装微信，且**登录的微信号与开发者工具一致**；
- 手机打开开发者选项与 USB 调试，`adb devices` 能识别为 `device`；
- 基础库不低于 2.25.1（真机调试 2.0），否则切回真机调试 1.0；
- 电脑已安装 Android SDK / platform-tools。

```bash
adb devices
python tests/miniprogram/run.py --platform android --serial 你的设备序列号
```

只连接一台设备时可省略 `--serial`，脚本会自动识别。

### 3.3 iOS 真机

```bash
python tests/miniprogram/run.py --platform ios --serial 设备UDID
```

需先在开发者工具中完成 iOS 真机调试授权（参考官方「真机测试」文档）。

### 3.4 只生成配置

```bash
python tests/miniprogram/run.py --platform ide --prepare-only
# 之后可直接执行（工作目录为 tests/miniprogram）
minitest -s suite.json -c configs/config.ide.json -g
```

### 3.5 手动指定路径

| 参数 | 说明 | 环境变量 |
| --- | --- | --- |
| `--project-path` | 小程序编译产物目录 | - |
| `--dev-tool` | 微信开发者工具 CLI | `MINIUM_DEV_TOOL_PATH` |
| `--serial` | 真机序列号 | `MINIUM_DEVICE_SERIAL` |
| `--auto-port` | minium 自动化端口，默认 9420 | - |
| `--element-timeout` | 元素等待超时（秒），默认 15 | `MINIUM_TIMEOUT` |
| `--boot-wait` | 预热后等待小程序首帧渲染的秒数，默认 45 | - |
| `--retry-failed` | 整轮结束后对失败用例自动重跑的轮数，默认 1，`0` 关闭 | - |
| `--close-ide` | 执行结束后关闭开发者工具（CI 场景） | - |
| `--appid` | 临时替换编译产物中的 appid（如 `touristappid` 或自己的测试号），执行完自动还原 | - |

`dist/dev/mp-weixin` 与 `dist/build/mp-weixin` 同时存在时，脚本自动选择 `app.json` 最新的一份，
并校验产物页面是否少于 `src/pages.json`，产物过期时会提示重新编译。

### 3.6 首类用例 setUp 失败（`Cannot read properties of undefined`）

现象：每个会话的第一个测试类必然报

```
minium.framework.exception.MiniCommandError: Uncaught Cannot read properties of undefined (reading 'showToast')
...
File ".../suite.py", line 64, in _handleClassSetUp
```

原因（已定位到 minium 源码）：配置里带 `project_path` 时，`wx_minium.launch_dev_tool()`
会先执行 `cli open` 再 `cli auto`，随后只 `time.sleep(10)` 就连接并注入 native hook。
`cli auto` 会重启小程序，uni-app 产物首帧在 10 秒内往往还没渲染完，
`App` 拿不到当前页面，`hook_wx_method()` 里的 `_evaluate_js` 直接抛错，
导致该测试类的 `setUp` 整体失败。

此外 `minitest.init_miniprogram()` 里驱动 `g_minium` 是**进程内全局单例**：
只有真正成功的第一次初始化才缓存驱动，之后所有测试类复用。
因此只要第一次初始化失败，就会连带首类全部用例报错。

已知处理与限制：

1. `--boot-wait`（默认 45 秒）延长预热后的等待，降低概率，但**不能根除**
   （minitest 自己还会再 `cli open` + `sleep(10)`）；
2. `--retry-failed`（默认 1 轮）在整轮结束后把失败用例按模块聚合成一份临时用例集，
   用一个进程跑完（原逐条重跑每条约 35 秒冷启动）；偶发失败可恢复，
   稳定的首个类冷启动失败通常仍会复现；退出码由「是否仍有失败用例」决定，
   有失败即返回 1，便于 CI 判定；
3. **不要用 `--module` 只跑单个模块**：唯一类就是首类，必然失败，
   请改用完整 `suite.json` 执行，或先跑一次全量让驱动建立后再单跑；
4. `--connect-only` 可跳过 minitest 的 `cli open/auto` 直接复用 run.py 预热的会话，
   单模块验证可临时用，但全量执行时会导致部分类报
   `Cannot destructure property 'rawPath' ...`，不建议常开。

彻底修复需升级 minium（调整 `launch_dev_tool` 里的固定 sleep）或改用
`miniprogram-automator` 直连方案，属后续优化项。

## 4. 测试报告

- 运行时默认带 `minitest ... -g`，报告产物在 `tests/miniprogram/outputs/`；
- 默认 `auto_capture: "error"`：只在用例报错时截一张，不会给每条断言都存图（图多会拖慢执行并增加连接超时风险）；
- 需要额外留证时，可在用例中调用 `self.shot("名称")`；

### 单文件报告（双击即可打开，推荐）

每次执行结束会额外生成一个自包含的 HTML（数据、样式、失败截图全部内联）：

```text
tests/miniprogram/outputs/report.html
```

不需要起服务，直接双击用浏览器打开即可。只想用已有结果重新生成：

```bash
# 方式一：走统一入口
python tests/miniprogram/run.py --html-only

# 方式二：直接调用生成器（不经过 run.py）
python tests/miniprogram/html_report.py
python tests/miniprogram/html_report.py <outputs目录> -o <目标html>
```

报告内容：

- 执行环境：平台/设备/系统/基础库/屏幕、AppID、编译产物目录、minium 与 Python 版本、开发者工具版本；
- 汇总统计：用例总数、通过、失败/错误、跳过、执行通过率、总耗时、平均/最长耗时、断言总数；
- 按模块统计：每个模块的用例数、通过/跳过/失败、断言数、耗时、通过率进度条；
- 用例明细：结果、模块、用例名、说明、断言通过数、耗时、执行时间、时间线（甘特条）；
- 点击任意用例行展开：断言逐条结果、失败/错误堆栈、用例文件与行号、失败截图；
- 支持搜索、模块下拉筛选、状态筛选，样式适配打印。

### minium 原生报告（需要静态服务器）

```bash
# 方式一：测试结束后自动启动预览服务并打开浏览器
python tests/miniprogram/run.py --platform ide --serve

# 方式二：手动启动（注意 -d 要用能访问到的路径）
python -m http.server 12345 -d tests/miniprogram/outputs
# 浏览器打开 http://127.0.0.1:12345/
```

> `-d` 是相对于**当前所在目录**的路径，若在 `C:\Users\xxx` 下执行会 404，
> 请先 `cd /d F:\XCX\xcx\bz-main-vue3` 或直接写绝对路径。

## 5. 用例清单

| 文件 | 覆盖内容 | 依赖后端 |
| --- | --- | --- |
| `test_01_app_launch` | 冷启动进入登录首页、入口文案与主视觉、运行环境信息 | 否 |
| `test_02_login_navigation` | 员工登录 / 访客登录入口、导航返回、用户协议与隐私政策、选择被访人页 | 否 |
| `test_03_staff_login_form` | 协议必勾选、工号必填、密码必填、协议勾选切换、密码可见性切换 | 否（不发登录请求） |
| `test_04_visitor_booking_form` | 预约表单字段、未选被访人不可提交、时间选择器打开/取消/确定回填、同行人与我的预约入口 | 否 |
| `test_05_companion_flow` | 添加同行人表单、必填校验、保存到本地缓存、列表回显与计数 | 否 |
| `test_06_tabbar_workbench` | 消息中心、工作台 10 个模块、我的页面菜单、自定义 tabBar | 否 |
| `test_07_mine_subpages` | 个人信息、设置、关于、修改密码四个子页面渲染 | 否 |
| `test_08_record_pages` | 来访记录、访问记录详情、我的预约（需登录态，默认 skip） | 是（默认跳过） |
| `test_09_message_detail` | 消息首页卡片、消息详情（待办）页结构 | 否 |
| `test_10_booking_inputs` | 预约表单 12 个字段标签、姓名/手机/企业/车牌/事由输入交互 | 否 |
| `test_11_attendance_pages` | 我的考勤、签到、发起申请、选择类型、我的申请、申请列表/详情、我的审批、我的假期、访客审批、审批任务详情（11 个页面） | 否（不点提交类按钮） |
| `staff_login_e2e` | 真实员工登录 → 工作台 → 我的页面用户信息 | 是（默认不执行） |

### 可选：真实登录冒烟

```bash
set MINIUM_TEST_USERNAME=E10001
set MINIUM_TEST_PASSWORD=你的密码
python tests/miniprogram/run.py --platform ide --module cases.staff_login_e2e
```

## 6. 断言约定

- `wx.showToast` / `uni.showModal` 由微信原生层渲染，不属于页面节点；脚本通过「页面未跳转 +
  关键元素仍在」验证前端校验生效，不直接断言提示文案。
- 后端数据不做断言：列表页只断言页面结构，或「有数据」与「空态」二者其一存在。
- `custom-tab-bar` 节点是否可被元素查询接口获取取决于基础库版本；当前环境未暴露时会打印
  警告并跳过点击断言，不阻塞流水线。
- 每个用例开始前会清理 `App-Token`、同行人等本地缓存，保证用例相互独立。

## 7. 常见问题

| 现象 | 处理 |
| --- | --- |
| `目录中没有 app.json` | 先执行 `npm run dev:mp-weixin` 或 `npm run build:mp-weixin` |
| `未找到微信开发者工具 cli.bat` | 用 `--dev-tool` 或环境变量 `MINIUM_DEV_TOOL_PATH` 指定（脚本也会从已运行的开发者工具进程推断） |
| `minitest` 命令不存在 | 重新安装 minium；脚本会自动查找 `<Python>/Scripts/minitest.exe`，无需改 PATH |
| `MiniLaunchError: 错误 需要重新登录 (code 10)` | 开发者工具未登录，先扫码登录，可用 `cli.bat islogin` 检查是否为 `{"login": true}` |
| `登录用户不是该小程序的开发者 (code 10)` | 当前微信号没有该 appid 的开发权限：让管理员在公众平台「成员管理」添加，或换用有权限的 appid（`--appid`） |
| 无 AppID 模式启动后 `callWxMethod ... timeout` | 开发者工具不支持在 `touristappid` 下做自动化，必须使用有开发权限的真实 appid |
| pip 下载超时 / WinError 32 | 加国内镜像 `-i https://pypi.tuna.tsinghua.edu.cn/simple`，并关闭其他占用临时文件的 pip 进程 |
| 真机获取不到元素 | 切换真机调试 2.0、升级基础库、清理缓存后重新编译 |
| `Port 9420 is in use` | 上次自动化会话未释放。`run.py` 会自动结束占用端口的 `wechatdevtools` 残留进程并重试一次；也可手动 `taskkill /f /im wechatdevtools.exe` |
| Python 版本过低 | 使用 Python 3.8+ 新建虚拟环境后重新安装 minium |

## 8. 环境自检（_probe）

怀疑 minium 与开发者工具的自动化链路有问题时，用自带极简工程自检（与业务代码无关）：

```bash
cd tests/miniprogram/_probe
"D:\django_python39\Python3\Scripts\minitest.exe" -m probe_case -c config.json
```

- 输出 `PROBE TEXT: hello minium`：链路正常，问题在本项目编译产物；
- 卡在 `[call App.callWxMethod] receive from remote timeout`：开发者工具的自动化通道异常，
  优先升级开发者工具（本项目已验证：`v1.06.2307260` + minium 1.6.1 会出现该超时）。

## 9. 维护建议

- 用例选择器与页面 class 一一对应，页面重构改 class 时同步更新对应用例；
- 新增页面按 `test_0x_*.py` 连续编号，只断言前端可观测结果；
- 不要把后端业务数据、接口返回体写进断言，避免环境差异导致误报；
- `configs/` 与 `outputs/` 为本机产物，已在 `.gitignore` 中忽略。
