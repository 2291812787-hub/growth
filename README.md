# 数学成长记（Growth）· WKWebView 套壳

把一个 GitHub Pages 上的静态页（成长档案 · 2026级）装进 iOS App，只给自己测试用。

**核心设计：App 里不存任何数据副本。** 页面数据全内嵌在
`https://qls2026.github.io/students-2026/` 的 `const DATA` 里，
所以网页更新 → App 下拉刷新即生效，不需要重新打包。

---

## 现状（2026-12-16）

| 项 | 值 |
|---|---|
| App 名 | 数学成长记 |
| Bundle ID | `top.webchangming.growth` |
| ASC App ID | `6847720271` |
| Bundle ID 资源 ID | `98ARVZK4B6` |
| SKU | `growthmath2026` |
| Team | `M9J47QVZX7` |
| GitHub | `2291812787-hub/growth`（**公开库**，见坑 #1） |
| 部署目标 | iOS 16.0，仅 iPhone |

---

## 构建

```sh
# 触发（带上传 TestFlight）
gh workflow run TestFlight -f build=5 -f upload=true
# 或直接 push 到 main（push 不带 upload=true，只打包不传）
```

CI 全流程：现场签证书 → 导 keychain → xcodegen → archive → export → altool 上传。

---

## 踩过的坑（血泪，别再踩）

### 1. 私有库 Actions 额度耗尽 → job 根本不启动
表现：**2 秒结束、`runner_name` 为空、steps 列表为空**。
不是 YAML 错、不是代码错，是私有库的 macOS 分钟数用完了，
整个账号的 macOS runner 都受影响。

→ **用公开库**。代码里没有密钥（密钥全在 Actions Secrets），公开无风险。

### 2. 不要 `pip install cryptography`
macOS runner 是 externally-managed 环境，`pip install` 直接报错退出。
而且 GitHub 的 macos runner **已经预装 cryptography**。想确认就写：
```sh
python3 -c "import cryptography; print(cryptography.__version__)"
```

### 3. pkcs12 的正确模块路径
```python
from cryptography.hazmat.primitives.serialization import pkcs12
pkcs12.serialize_key_and_certificates(...)   # 不是 serialization.pkcs12
```

### 4. `security import` 不接受「无密码」的 p12
`-P ""` 会报 `MAC verification failed during PKCS12 import`。
cryptography 生成的加密 p12 也会因为 PBES2 变体不兼容而报同样错。

→ **正解：用 openssl 转成 PEM 再导入**
```sh
openssl pkcs12 -in ci_dist.p12 -passin pass: -nodes -out keys.pem
cat keys.pem | security import /dev/stdin -k "$KC" -P "" \
  -T /usr/bin/codesign -T /usr/bin/security -A
```

### 5. iOS 17 专属 API 会直接编译失败
部署目标是 **iOS 16**，以下写法会报 `only available in iOS 17.0 or newer`：
- ❌ `.onChange(of:) { old, new in }` → ✅ `.onChange(of:) { new in }`
- ❌ `.snappy` → ✅ `.easeInOut(duration:)`
- ❌ `.topBarLeading` / `.topBarTrailing` → ✅ `.navigationBarLeading` / `.navigationBarTrailing`

### 6. iPad + 仅竖屏 = 上传被拒（90474）
`TARGETED_DEVICE_FAMILY = "1,2"` 同时只声明 `UIInterfaceOrientationPortrait` 时，
Apple 强制要求 iPad 支持全部四个方向（多任务要求）。

→ **改成 `TARGETED_DEVICE_FAMILY: "1"`**（仅 iPhone），问题消失。

### 7. ExportOptions 手动签名必须写映射
如果 project 用 `CODE_SIGN_STYLE: Manual`，export 阶段**不会自动找**描述文件。
必须在 ExportOptions.plist 里显式写：
```xml
<key>signingStyle</key><string>manual</string>
<key>signingCertificate</key><string>Apple Distribution</string>
<key>provisioningProfiles</key>
<dict><key>top.webchangming.growth</key><string>Growth CI AppStore</string></dict>
```
否则报 `exportArchive "Growth.app" requires a provisioning profile`。

### 8. 描述文件同名会 409
`Multiple profiles found with the name 'Growth CI AppStore'`。
`tools/ci_cert.py` 里已加逻辑：**建之前先 GET 出同名的全删掉**。
手动清理：
```sh
# 列出 + 删除所有 Growth 相关失效描述文件
python3 - <<'PY'
import sys; sys.path.insert(0,'meditation/tools'); import asc
K="9RRYYCR8HW"
code,d=asc.call("GET","/v1/profiles?limit=100&fields[profiles]=name",key_id=K)
for p in d["data"]:
    if "Growth" in p["attributes"]["name"]:
        print(p["id"], asc.call("DELETE",f"/v1/profiles/{p['id']}",key_id=K)[0])
PY
```

### 9. 分发证书上限 2 张
`ci_cert.py` 每次 CI 现场签一张新的，所以会先删最旧的那张。
**注意**：这会连带影响其他 App 的签名（它们共享同一批证书），
但因为每次构建都重新签、且描述文件同步重建，实际没有影响。

### 10. 沙盒访问 github.com 不稳定
表现：`OpenSSL SSL_read: ... unexpected eof while reading` 或
`Failed to connect to github.com port 443 after 134s`。

→ 加 `-c http.version=HTTP/1.1` 并**重试几次**（通常第 2-3 次成功）。

---

## App Store Connect 的坑

### API 不能建 App
`POST /v1/apps` 返回 **403 FORBIDDEN_ERROR**：
> The resource 'apps' does not allow 'CREATE'. Allowed operations are: GET_COLLECTION, GET_INSTANCE, UPDATE

→ 建 App 只能走网页。

### 网页「新建 App」的 React 受控表单
`select#bundleId` / `#primaryLocale` 里**根本没有 `<option>` 元素**，
只有一个纯文本节点。浏览器会把它显示成「看起来已选中」，
但 `.value` 是空字符串 → React 校验不过 → 「创建」按钮 `disabled=true`。

→ 正解（需要 execute JS 权限）：
```js
while (el.firstChild) el.removeChild(el.firstChild);
const o = document.createElement('option');
o.value = 'top.webchangming.growth';  // 或 'zh-Hans'
o.textContent = 'Growth Math - top.webchangming.growth';
el.appendChild(o);
el.selectedIndex = 0;
el.dispatchEvent(new Event('input', {bubbles: true}));
el.dispatchEvent(new Event('change', {bubbles: true}));
```

### 两把 ASC 密钥只有一把能用
- ✅ `AuthKey_9RRYYCR8HW.p8`
- ❌ `AuthKey_44W7L866HJ.p8`（401 NOT_AUTHORIZED）

**CI 里一律用 `9RRYYCR8HW`**。

---

## 文件结构

```
growth/
├── project.yml                 # XcodeGen 配置（改名字/版本号/签名在这）
├── Sources/App/
│   ├── GrowthShell.swift       # @main 入口
│   ├── Site.swift              # 网址 + App 名（换页面只改这里）
│   ├── WebModel.swift          # WKWebView 单例 + 搜索/刷新/离线
│   ├── WebDelegates.swift      # 导航代理
│   └── RootView.swift          # 界面：工具栏/搜索栏/离线横幅
├── Resources/Assets.xcassets/
│   └── AppIcon.appiconset/icon-1024.png   # 小树苗（AI 生成，满版无圆角）
├── tools/
│   ├── ci_cert.py              # CI 现场签发证书+描述文件
│   ├── icon_kid.py / icon_leaf.py / icon_variants.py   # 落选图标存档
│   └── make_icon.py
└── .github/workflows/testflight.yml
```

## 改内容 vs 改 App

| 想改什么 | 怎么做 | 要不要重新打包 |
|---|---|---|
| 学生名单、成绩、记录 | 改 GitHub Pages 页面推上去 | **不需要**，下拉刷新即可 |
| App 名字 / 图标 | 改 `project.yml` / 换 icon-1024.png | 需要 |
| 原生功能（搜索、分享…） | 改 Swift | 需要 |

---

## 遗留

- 页面内标题仍是「成长档案 · 2026级」——用户决定保持原样，导航栏固定显示「数学成长记」
- 图标外面那圈是满版设计，iOS 会自己裁圆角，**不会有双重圆角**