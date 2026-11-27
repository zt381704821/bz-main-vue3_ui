---
name: IOE Uni-App
description: 以企业蓝和现有影像为环境、以实体白卡承载业务、仅在底部菜单使用克制玻璃的微信小程序设计系统
colors:
  brand: "#0B63CE"
  brand-mid: "#2396D8"
  brand-light: "#4DA8E5"
  brand-dark: "#084AA0"
  brand-soft: "#E8F2FD"
  canvas: "#F4F7FA"
  canvas-soft: "#F7F9FC"
  surface-solid: "#FFFFFF"
  surface-glass: "rgba(245, 250, 255, 0.78)"
  surface-glass-strong: "rgba(248, 252, 255, 0.90)"
  glass-solid: "rgba(248, 252, 255, 0.96)"
  glass-line: "rgba(255, 255, 255, 0.72)"
  line: "#EEF1F5"
  line-strong: "#E1E7EF"
  text: "#1A1D28"
  text-sub: "#7A869A"
  text-tab: "#657287"
  text-weak: "#B0B7C3"
  text-inverse: "#FFFFFF"
  success: "#22C55E"
  success-soft: "#E6F9EF"
  warning: "#FF9800"
  warning-soft: "#FFF4E5"
  danger: "#FF5252"
  danger-soft: "#FFEBEE"
typography:
  display:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', sans-serif"
    fontSize: "40rpx"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "0"
  headline:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', sans-serif"
    fontSize: "34rpx"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "0"
  title:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', sans-serif"
    fontSize: "30rpx"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "0"
  body:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', sans-serif"
    fontSize: "28rpx"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0"
  label:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', sans-serif"
    fontSize: "24rpx"
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: "0"
rounded:
  sm: "12rpx"
  md: "16rpx"
  lg: "20rpx"
  xl: "24rpx"
  entry: "28rpx"
  sheet: "48rpx"
  pill: "999rpx"
spacing:
  xs: "8rpx"
  sm: "12rpx"
  md: "16rpx"
  lg: "24rpx"
  xl: "32rpx"
  xxl: "48rpx"
components:
  button-primary:
    backgroundColor: "linear-gradient(135deg, #0B63CE, #4DA8E5)"
    textColor: "{colors.text-inverse}"
    typography: "{typography.title}"
    rounded: "48rpx"
    height: "96rpx"
    padding: "0 32rpx"
  button-secondary:
    backgroundColor: "{colors.surface-glass-strong}"
    textColor: "{colors.brand}"
    typography: "{typography.title}"
    rounded: "{rounded.pill}"
    height: "96rpx"
    padding: "0 32rpx"
  glass-card:
    backgroundColor: "{colors.surface-glass}"
    textColor: "{colors.text}"
    rounded: "{rounded.xl}"
    padding: "24rpx"
  input:
    backgroundColor: "{colors.canvas-soft}"
    textColor: "{colors.text}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    height: "92rpx"
    padding: "0 24rpx"
  nav-brand:
    backgroundColor: "{colors.brand}"
    textColor: "{colors.text-inverse}"
    typography: "{typography.headline}"
    height: "88rpx"
    padding: "0 16rpx"
  tabbar-glass:
    backgroundColor: "{colors.surface-glass-strong}"
    textColor: "{colors.text-tab}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    height: "104rpx"
    padding: "8rpx 12rpx"
---

# Design System: IOE Uni-App

## Overview

**Creative North Star: “企业蓝上的清晰白卡”**

IOE 小程序以企业蓝和现有影像建立可信环境，业务内容放在高不透明白卡上。它是高频使用的企业工具：信息、状态和操作优先于材质。

液态玻璃只保留在自定义底部菜单。登录、工作台、消息、表单和列表使用实体表面或品牌色块，不用透明卡片堆叠。玻璃的液态感来自轻微背景模糊、内侧高光和柔和边缘，不使用大型水滴、写实玻璃球或强烈光晕。

现有企业素材是视觉来源，不用生成图片替代：

- 登录背景：`/static/images/cosco-login/bg.png`
- IOE 标志：`/static/images/cosco-identity/logo.png`
- 登录辅助地图：`/static/images/cosco-identity/world-map.png`
- 工作台横幅：`/static/images/banner/banner01.jpg` 至 `banner03.jpg`

**Key Characteristics:**

- 企业蓝色环境连续贯穿导航、Hero 和页面背景，不出现生硬色块切割。
- 玻璃只用于建立层级，不用于填满页面。
- 第一层容器允许玻璃，嵌套内容优先使用纯色或极浅色表面。
- 所有功能图标使用统一 SVG，不使用 emoji、Unicode 符号或不同风格的位图图标。
- 文本对比度、触控尺寸和小程序性能优先于视觉效果。

## Colors

色彩采用单一企业蓝体系配合冷白中性色；语义色只表达状态，不承担装饰。

### Primary

- **IOE 企业蓝**：主操作、选中状态、品牌导航和关键数据。
- **数字海蓝**：企业蓝与浅蓝环境之间的过渡，仅用于渐变和高光。
- **清澈浅蓝**：玻璃表面的环境反射、图标底色和柔和背景。
- **深海蓝**：深色图片蒙层、按压态和高对比品牌区域。

### Neutral

- **云雾画布**：普通页面默认背景。
- **冷白实体面**：高密度卡片、表单和不支持模糊时的回退表面。
- **乳白玻璃面**：导航、TabBar、核心操作卡和一级浮层。
- **墨色正文**：标题、正文和关键值。
- **蓝灰辅助字**：说明、时间、次要信息。
- **雾灰弱字**：占位符、禁用内容和非关键元数据。

### Semantic

- 成功使用绿色，同时配合文字或图标，禁止只靠颜色表达。
- 警告使用橙色，主要用于待处理、即将超时和需确认状态。
- 危险使用红色，仅用于删除、拒绝、注销和不可逆操作。

**The 20/80 Rule.** 玻璃只出现在底部菜单。页面主体保持实体白卡和高对比文字。

**The Blue Continuity Rule.** 品牌蓝区域与浅色内容区必须通过渐变、图片蒙层或半透明表面自然过渡，禁止导航蓝直接硬切白色内容。

**The Semantic Restraint Rule.** 业务状态色不得被用作普通图标背景或装饰渐变。

## Typography

**Display Font:** 系统中文无衬线字体，优先使用 PingFang SC。  
**Body Font:** 与 Display 相同，保证微信小程序不同设备上的稳定性。  
**Numerals:** 时间、考勤数据和版本号使用系统字体的等宽数字能力；不引入装饰性等宽字体。

**Character:** 字体表达清晰、克制和可信。层级依靠字号、字重和留白建立，不使用渐变文字、描边文字或过度字距。

### Hierarchy

- **Display**（700，40rpx）：用户姓名、关键页标题或大状态；一个页面最多一处。
- **Headline**（700，34rpx）：导航标题、模块级主标题。
- **Title**（600，30rpx）：卡片标题、表单区块标题、主要按钮。
- **Body**（400，28rpx）：表单值、列表主信息和正文。
- **Label**（500，24rpx）：辅助信息、TabBar、状态标签和时间。
- **Micro**（400，22rpx）：仅用于不影响决策的元数据，禁止承载关键业务信息。

英文副标题只用于登录身份等品牌场景，字号为中文标题的约 65%，透明度不低于 75%。普通业务页面不重复提供装饰性英文。

**The One Display Rule.** 每个页面只有一个 Display 级视觉焦点；其余内容必须回落到 Headline 或以下。

**The No Decorative Type Rule.** 不使用渐变文字、发光文字、全大写英文装饰标签或超宽字距。

## Layout

小程序以 750rpx 设计基准构建，内容遵循安全区和微信胶囊区域。默认页面左右边距为 24rpx；表单页可使用 32–44rpx；一级区块间距为 24rpx，区块内部间距为 16rpx。

页面结构分为四类：

1. **品牌入口页**：顶部使用现有企业图，白色内容板从图片下沿上叠，标志和登录入口都在白板上。
2. **三大主 Tab 页**：内容可滚动，底部为悬浮玻璃 TabBar，并为安全区预留至少 152rpx。
3. **业务表单页**：固定导航、分组表单、底部主操作；表单表面为实体白。
4. **列表与详情页**：状态和决策信息先于装饰；操作区靠近拇指区，危险操作与主操作分离。

### Login Identity Layout

- 顶部使用现有 `/static/images/cosco-login/bg.png`，`widthFix` 铺在 `#1E6FDE → #0B63CE → #5EAAFF` 渐变上，图片透明度 0.92。
- 白色内容板 `margin-top: -60rpx`，顶部圆角 48rpx，左右内边距 48rpx，盖住图片下沿。
- IOE 标志 268rpx，放在白板内居中；世界地图作为标志背后的 6% 透明度装饰，不单独占一层背景。
- 员工入口为实体 `#0B63CE`，访客入口为白底加 `#E8ECF2` 描边；圆角 28rpx，最小高度 130rpx，间距 20rpx。
- 入口使用 `app-svg`：员工 `user` / 白色，访客 `users` / 品牌色。中文 34rpx，英文副标题 22rpx。
- 登录入口不使用玻璃，也不悬浮在企业图片上。

### Main Tab Layout

- 工作台先放 280rpx 高、24rpx 圆角的企业横幅，再按业务域放白色区块。当前区块为考勤、访客；消费、门禁按同一结构追加。
- 消息页顶部是企业蓝渐变摘要卡，列表为实体白卡，条目不使用玻璃。
- 我的页从 `#0B63CE` 连续过渡到 `#F4F7FA`，头像与姓名属于同一身份行；页面只承载身份、账号和通用设置。

### Module Expansion Layout

- 工作台模块必须由配置数组驱动，每个模块包含稳定的 `key`、标题、色调和入口集合。
- 新增消费或门禁功能时追加模块区块，不修改既有考勤、访客区块结构。
- 每行固定四个入口；单模块常用入口建议不超过八个，更多功能收进“全部”二级页。
- 模块顺序按使用频率和角色权限决定；无权限模块整体隐藏，禁止留下不可点击的灰色空入口。
- 入口对象统一使用 `key`、`name`、`icon`、`route` 和可选权限字段，页面不得按模块复制新的点击逻辑。
- 模块图标必须来自统一 SVG 系统；消费、门禁等新增模块先补齐语义图标，再接入入口。
- “我的”页面不作为业务模块的备用入口。消费账户、门禁身份等个人状态如需展示，应作为身份信息的次级状态或进入独立详情页。

### Profile Layout

- 身份区采用横向布局：128rpx 头像位于左侧，姓名、部门和工号位于右侧。
- 头像为白底圆形，4rpx 白色描边；右下角 42rpx 企业蓝圆形相机标识说明可编辑。
- Hero 渐变为 `#0B63CE → #1A78D4 → #75B4E5 → #E4F0F9 → #F4F7FA`。
- 整个身份行进入个人资料；头像编辑与资料查看的触控行为必须明确分离。
- 菜单使用一个高不透明分组容器和分割线，不为每一项创建独立玻璃卡。
- 版本信息并入“关于我们”；退出登录使用低权重危险色，不使用品牌主按钮样式。

**The One Hero Rule.** 一个页面最多只有一个大面积视觉焦点；轮播、主任务卡和大统计不得同时争夺首屏。

**The Thumb-Zone Rule.** 高频主操作放在屏幕下半部或固定操作区，触控区域不得小于 88rpx。

## Elevation & Depth

深度采用“环境分层”而不是堆叠阴影。页面背景是最底层；实体内容面位于其上；玻璃导航、TabBar 和一级浮层是最高层。玻璃材质由背景模糊、轻微透明、内侧高光和有方向的柔和阴影共同完成。

### Shadow Vocabulary

- **实体卡片**：`0 4rpx 20rpx rgba(17, 45, 78, 0.06)`，用于普通内容容器。
- **玻璃浮层**：`0 12rpx 36rpx rgba(17, 45, 78, 0.14)`，用于 TabBar、底部操作和弹出层。
- **品牌操作**：`0 8rpx 28rpx rgba(11, 99, 206, 0.20)`，仅用于主要按钮或签到操作。
- **顶部内高光**：`inset 0 2rpx 0 rgba(255, 255, 255, 0.64)`，用于玻璃边缘，不与粗边框同时使用。

玻璃基础建议：

```scss
background: rgba(245, 250, 255, 0.78);
border: 1rpx solid rgba(255, 255, 255, 0.72);
box-shadow:
  inset 0 2rpx 0 rgba(255, 255, 255, 0.64),
  0 12rpx 36rpx rgba(17, 45, 78, 0.14);
backdrop-filter: blur(20rpx) saturate(120%);
```

不支持或性能不足时回退为 `rgba(248, 252, 255, 0.96)`，保持边框和阴影，禁止因缺少模糊而降低文字对比度。

**The First-Level Glass Rule.** 玻璃只用于自定义 TabBar。导航、工作台、登录入口和列表使用实体表面，玻璃容器内部不得再嵌套玻璃卡片。

**The Directed Shadow Rule.** 阴影必须有垂直偏移和柔和扩散，不使用零偏移发光描边。

## Shapes

形状以中等圆角矩形为主，圆角表达亲和而不玩具化。

- 输入框和紧凑控件使用 16rpx。
- 列表卡、菜单行和普通容器使用 20rpx。
- Hero、轮播和一级玻璃卡使用 24rpx。
- 底部 Sheet 顶部使用 40rpx。
- Pill 只用于主按钮、TabBar、状态标签和小型筛选，不用于大面积内容卡。
- 头像保持圆形，外侧仅允许一层玻璃环。
- 同一视觉层级不得混用三种以上圆角。

玻璃边缘保持平滑、薄而连续。禁止大型水滴轮廓、写实玻璃球、随机凸起或不规则厚透镜。

**The Proportional Radius Rule.** 卡片缩小时圆角同步缩小；紧凑操作卡不得沿用大型 Hero 的圆角。

## Components

### Navigation

- 自定义导航高度为 88rpx，顶部额外叠加系统状态栏高度。
- 品牌页导航可融入背景；业务子页使用企业蓝或高不透明冷白玻璃面。
- 标题居中，左右操作区最小宽度 64rpx，返回触控区不小于 88rpx。
- 玻璃导航只在背景可被感知时使用；纯白内容页不为了玻璃而增加透明。

### Floating Glass TabBar

- 三大主页面使用 `custom-tab-bar`，`pages.json` 中 `tabBar.custom` 为 true。
- 左右距离页面边缘 24rpx，底部距离为安全区加 16rpx。
- 高度 104rpx，圆角为 Pill。背景 `rgba(248, 252, 255, 0.90)`，模糊 `blur(24rpx) saturate(125%)`。
- 未选中文字为 `#657287`。选中项文字 `#0B63CE`，底为 `rgba(213, 234, 252, 0.62)`，同时更换图标。
- 按压缩放 0.94，过渡 120ms。选中底只覆盖当前项，不使用发光。

### Cards / Containers

- 普通信息卡优先使用实体白色或 88% 以上高不透明表面。
- 登录身份、工作台模块和消息列表使用实体卡，不使用玻璃卡。
- 普通内边距为 24rpx；高密度列表可降至 20rpx。
- 卡片只选择边框或阴影作为主要边界，不同时强化两者。
- 列表项之间优先使用间距或细分隔线，不为每一行创建悬浮卡。

### Buttons

- 主要按钮为企业蓝实体或轻微渐变，文字为白色，最小高度 88rpx。
- 玻璃按钮只用于背景图上的身份入口和次级操作。
- 危险按钮不使用品牌蓝；使用红色文字、浅红表面或确认弹窗。
- 按压态缩放不低于 `0.98`，持续 120–180ms；禁止明显弹跳。
- 加载态保留按钮宽度和标签语义，不用只剩旋转图标。

### Inputs / Fields

- 输入区使用高不透明浅色表面，禁止在复杂图片上直接输入。
- 高度 92rpx，左右内边距 24rpx；多行输入最小高度 140rpx。
- 聚焦通过企业蓝边框、浅蓝底色或清晰光标表达，不使用大范围光晕。
- 占位符与正文保持清晰层级；禁用状态需降低对比并阻止交互。
- 错误信息紧邻字段出现，说明问题和恢复方式，不只显示红框。

### Sheets / Dialogs

- 底部 Sheet 使用强玻璃面或冷白实体面，顶部圆角 40rpx，并适配底部安全区。
- 模态遮罩使用 `rgba(17, 38, 64, 0.45)`；一次只允许一个焦点层。
- 不需要打断用户或保护焦点的操作不得使用模态框。
- 审批、删除和退出登录必须说明操作对象和后果。

### Status, Empty and Loading States

- 状态必须由图标、文本和颜色共同表达。
- 空状态说明“当前没有什么”以及下一步可做什么；不可只写“暂无数据”。
- 骨架屏形状应贴合真实内容，不展示与最终布局无关的通用灰块。
- 网络错误提供重试入口，权限错误说明所需身份。

### Icons

- 统一使用 `app-svg` 与 `/static/icons/{brand,white,muted}/`。
- 常规图标为 28–40rpx，主功能图标可到 48rpx。
- 同一页面保持统一线宽、视觉尺寸和容器尺寸。
- 禁止 emoji、Unicode 箭头、不同来源的彩色图标混用。

### Signature: Login Identity Entries

- 入口铺满白板内容宽，圆角 28rpx，最小高度 130rpx，间距 20rpx。
- 图标区 64rpx、圆角 18rpx；中文 34rpx，英文副标题 22rpx。
- 员工入口为实体企业蓝和白色图标；访客入口为白底、品牌色文字和图标。
- 两张入口放在标志下方的白板里，不悬浮在顶部企业图上。

### Page Pattern Guidance

- **登录**：顶部企业图，白色圆角板承载标志和两个实体入口。
- **员工登录**：顶部保留品牌背景，输入表单使用高不透明白卡。
- **工作台**：横幅之下按考勤、访客分组；每组白卡、四列网格、84rpx 浅蓝图标底。消费、门禁追加同结构区块。
- **消息**：蓝渐变摘要卡加实体列表，列表项不使用玻璃。
- **签到**：时间和范围状态优先；签到按钮是实体品牌按钮，不做写实水晶球。
- **访客预约**：长表单分组，输入框使用浅色实体面。
- **审批/详情**：当前状态、申请人、时间和后果在首屏可见；通过与拒绝明确分离。
- **我的**：蓝色渐变身份行；账号设置使用单个高不透明分组，业务模块不进入该页。

### Motion

- 页面仅允许一个主要动效时刻，例如登录背景缓慢视差、签到按钮轻微光线移动或 Sheet 上滑。
- 普通状态变化使用 120–220ms；Sheet 使用 240–300ms。
- 使用平滑减速曲线，内容默认可见；禁止所有卡片逐个飞入。
- 不动画 `backdrop-filter` 或大面积模糊半径。
- 尊重用户减少动态效果的系统偏好；无法检测时保持动效短且可跳过。

### Performance and Fallback

- 单页同时存在的大面积 `backdrop-filter` 不超过两处。
- 列表滚动区域中的重复项不使用实时背景模糊。
- 图片预先压缩至目标显示尺寸的 1–2 倍，不加载超大原图。
- 低端设备和不支持模糊的平台使用强玻璃面回退，不改变布局。
- 开发者工具和真机均需检查安全区、图片裁切、滚动帧率和文字对比度。

## Do's and Don'ts

### Do:

- **Do** 使用当前 `/static/images/cosco-login/bg.png` 作为登录页企业背景，不用生成的港口照片替换。
- **Do** 保持品牌蓝从导航到 Hero、再到页面背景的连续过渡。
- **Do** 把玻璃只放在自定义 TabBar，业务卡片保持实体白。
- **Do** 为消息、工作台、我的三个主页面使用同一悬浮玻璃 TabBar。
- **Do** 保证正文和占位符至少达到 4.5:1 对比度，大字号至少达到 3:1。
- **Do** 保持最小 88rpx 触控区域，并适配顶部胶囊和底部安全区。
- **Do** 为加载、空、错误、禁用和权限不足状态提供明确文字。
- **Do** 在微信开发者工具和真实微信环境分别验证玻璃回退效果。

### Don't:

- **Don't** 把登录入口做成悬浮在企业图上的玻璃卡。
- **Don't** 使用大型水滴、写实玻璃球、厚透镜或满屏透明卡片。
- **Don't** 在玻璃卡内部继续嵌套玻璃卡。
- **Don't** 让背景图片穿过输入字段而降低可读性。
- **Don't** 用普通白色原生 TabBar 与玻璃页面混搭。
- **Don't** 使用 emoji、Unicode 符号或风格不一致的图标代替 SVG。
- **Don't** 同时使用粗边框、强阴影、发光和高透明度表达同一层级。
- **Don't** 为所有功能入口设置相同视觉权重；页面必须有明确主任务。
- **Don't** 仅依靠颜色表达成功、警告、审批或错误状态。
- **Don't** 为视觉效果牺牲滚动性能、文字对比度和安全区。
