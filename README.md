# IOE 小程序（Vue 3）

uni-app：Vue 3 + Vite，编译目标为微信小程序。

```bash
npm install
cp .env.example .env.development.local
cp .env.example .env.production.local
npm run dev:mp-weixin
```

微信开发者工具导入编译结果 `dist/dev/mp-weixin`（该目录下才有 `app.json`）。

提交前验证：

```bash
npm run lint
npm run test:unit
npm run build:mp-weixin
```

文档：

- [工程开发规范](./docs/ENGINEERING.md)
- [公共组件与 composables](./docs/COMPONENTS.md)
- [设计规范](./DESIGN.md)
- [接口文档](./docs/README.md)
- [小程序自动化测试（minium）](./tests/miniprogram/README.md)
