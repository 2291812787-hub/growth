# 数学成长记 · 工程状态

## 已完成
- Bundle ID 已注册：`top.webchangming.growth`（ASC 内部 ID `98ARVZK4B6`，Team `M9J47QVZX7`）
- 工程骨架：XcodeGen `project.yml`，App 名 `成长记`（本周后改 `数学成长记`）
- 图标：小树苗第二版（AI 生成，满版 1024，无双重圆角）
- Swift 源码：GrowthApp / WebModel / WebDelegates / RootView
  - WKWebView 直连 https://qls2026.github.io/students-2026/
  - 单例 webview、下拉刷新、离线横幅、原生搜索、分享
- ASC 密钥：**必须用 `AuthKey_9RRYYCR8HW.p8`**，`44W7L866HJ` 已失效（401）

## 阻塞点（2026-12-15 22:50）
App Store Connect 网页上「新建 App」弹窗的 React 受控表单，
浏览器自动输入后 `select#bundleId` / `#primaryLocale` 的 DOM 有值但 React state 没同步，
导致「创建」按钮始终 disabled。

绕法（按优先级）：
1. **用真机输入法**：在弹窗里用 iOS 键盘逐字敲，React 能收到真实 input 事件
2. 或者：手点下拉框选值（不要用 type 动作，要用真实 click 选中 option）
3. 或者：直接让用户在网页上手填（30 秒）

## API 限制（已确认）
App Store Connect API 的 `apps` 资源 **不允许 CREATE**（403 FORBIDDEN_ERROR），
只能 GET/UPDATE。所以建 App 这一步无法用 API 完成，必须走网页。
