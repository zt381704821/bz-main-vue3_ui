# 小程序文档

客户端工程是与旧工程同级的 `ioe/xcx`（Vue 3 + Vite + Pinia）。接口契约仍对单体后端 `ioedream-cloud-starter`（端口 8080）的 `/wxApi`。

| 文档 | 内容 |
|------|------|
| [ENGINEERING.md](./ENGINEERING.md) | 目录分层、环境配置、编码约束和质量门禁 |
| [COMPONENTS.md](./COMPONENTS.md) | 公共组件与 composables 使用说明 |
| [小程序API规范.md](./小程序API规范.md) | 路径、版本、响应体、鉴权、`baseUrl` |
| [小程序登录密码设计.md](./小程序登录密码设计.md) | 员工登录与改密 |
| [小程序考勤API-v1.md](./小程序考勤API-v1.md) | 考勤接口 v1 |
| [小程序考勤API-v2.md](./小程序考勤API-v2.md) | 考勤接口补充 |
| [04-访客小程序接口对接详细文档.md](./04-访客小程序接口对接详细文档.md) | 访客预约与审批 |

请求根地址由 `.env.*.local` 的 `VITE_APP_BASE_URL` 提供，配置方式见 [ENGINEERING.md](./ENGINEERING.md)。
