# Phantom 应用源（Feather / AltStore）

这是一个**非官方**软件源，整理并校验 [huami1314](https://github.com/huami1314) 的五个仓库，以及 [Ping-2o/lara-f2](https://github.com/Ping-2o/lara-f2)、[zxsos/HGhubX](https://github.com/zxsos/HGhubX)、[zerx-lab/FluxDown](https://github.com/zerx-lab/FluxDown)、[34306/jinsb](https://github.com/34306/jinsb) 当前最新正式版 Release 中的 IPA。安装包直接指向对应 GitHub Release 的官方资产；本软件源不托管、不修改、也不代替你签名任何 IPA。

## 在 Feather 中导入

复制下面的软件源地址，在 Feather 的「Sources / 软件源」中点击右上角 `+`，粘贴后保存：

```text
https://sjzcook.github.io/feather-source/repo.json
```

备用地址（GitHub Raw）：

```text
https://raw.githubusercontent.com/sjzcook/feather-source/main/repo.json
```

导入后应能看到 9 个应用。点击下载会从上游 GitHub Release 获取对应 IPA，随后仍按 Feather 的正常流程使用你自己的证书签名并安装。

## 当前收录

<!-- UPDATE_META:START -->
核对日期：2027-01-01（Asia/Shanghai）。每个应用只列出最新正式版的 IPA；`.tipa` 为 TrollStore 伪签包，不适用于 Feather 重签，因此未收录。
<!-- UPDATE_META:END -->

<!-- APPS_TABLE:START -->
| 应用 | Bundle ID | 版本（Build） | IPA 大小 | Release 发布时间（UTC） | 上游说明的系统要求 |
| --- | --- | --- | ---: | --- | --- |
| [Awe](https://github.com/huami1314/Awe/releases/tag/v1.1.2) | `com.huami.awe` | 1.1.2（4） | 8,297,361 字节 | 2026-12-28 13:51:04 | iOS 26+ |
| [Facet](https://github.com/huami1314/Facet/releases/tag/v0.4.12) | `com.huami.facet` | 0.4.12（13） | 4,251,661 字节 | 2026-12-31 08:22:32 | iOS/iPadOS 27.0–27.2.1 |
| [Orca iOS](https://github.com/huami1314/orca-ios/releases/tag/v0.2.1) | `com.thm.orcaios` | 0.2.1（13） | 20,966,216 字节 | 2026-12-26 16:23:01 | iOS 26+ |
| [GestaltX](https://github.com/huami1314/GestaltX/releases/tag/v1.2.4) | `com.huami.gestultx` | 1.2.4（12230121） | 7,142,403 字节 | 2026-12-22 17:32:00 | iOS/iPadOS 26.0+，上游声明适配至 27.4 beta |
| [WCLab](https://github.com/huami1314/WCLab/releases/tag/v2.0.6) | `com.huami.wclab` | 2.0.6（12311621） | 1,164,982 字节 | 2026-12-31 08:22:18 | iOS 16.0+ |
| [lara-f2](https://github.com/Ping-2o/lara-f2/releases/tag/v2.0.4-terminus) | `com.roooot.lara` | 2.0.4（52） | 15,668,370 字节 | 2026-12-28 20:35:38 | iOS 27.0–27.2.1（需匹配机型与构建） |
| [HGhubX](https://github.com/zxsos/HGhubX/releases/tag/v3.10.4) | `com.hghubx.app` | 3.10.4（3.10.4） | 21,911,095 字节 | 2026-12-30 12:02:29 | iOS 15.0+ |
| [FluxDown](https://github.com/zerx-lab/FluxDown/releases/tag/v0.6.14) | `com.fluxdown.app` | 0.6.14（20261211.014156） | 35,825,390 字节 | 2026-12-11 04:12:44 | iOS 26.1+ |
| [jinsb](https://github.com/34306/jinsb/releases/tag/2.6.0) | `com.34306.jinsb` | 2.6.0（1） | 4,102,203 字节 | 2027-01-01 09:00:08 | iOS 27.0–27.2.1（及 27.0 beta 3–27.2 beta） |
<!-- APPS_TABLE:END -->

说明：

- Bundle ID、版本、Build 来自各 IPA 的实际 `Info.plist`，不是根据仓库 README 的徽章推测。
- Facet 的 IPA `Info.plist` 写有 `MinimumOSVersion = 16.0`，但作者在 v0.4.5 的更新日志中明确写明当前仅支持 **iOS/iPadOS 27.0–27.2.1**。软件源采用作者声明的支持范围，不要仅因安装包能安装就假定所有功能可用。
- GestaltX 的 Bundle ID 拼写 `gestultx` 来自官方 IPA，未作修改。
- `lara-f2` 的最新 Release 标签是 `v2.0.4-terminus`；该 Release 来自 `terminus-only` 分支，正文称其为 off-main prerelease，但 GitHub API 的 `prerelease` 为 `false` 且 `releases/latest` 返回此版本，因此自动脚本按最新非预发布版本收录。IPA 内部版本为 `2.0.4`、Build `52`、Bundle ID `com.roooot.lara`，不代表上游稳定分支的版本。
- `lara-f2` 的 `Info.plist` 部署目标为 iOS 16.0，但作者当前仅支持 **iOS 27.0–27.2.1** 及配置数据库覆盖的精确机型与构建，不能据此认为 iOS 16–26 可用。
- `HGhubX` 在同一个 Release 中提供 Windows、macOS、Linux、Android、HarmonyOS、iOS 等多种资产，自动脚本只选择唯一的 `.ipa` 资产 `HGhubX_3.10.4_ios.ipa`，不会误取 APK、桌面安装包、TV 版或签名文件。其 IPA 内部版本与 `CFBundleVersion` 均为 `3.10.4`，Bundle ID 为 `com.hghubx.app`，最低系统为 iOS 15.0。
- `FluxDown` 的 GitHub `releases/latest` 当前返回正式版 `v0.6.14`；更高的 `v0.6.15-rc.1` 被上游标记为 `prerelease: true`，脚本不会将其作为稳定版。该 Release 同时包含桌面端、Android、NAS、服务器和 CLI 等大量资产，脚本只选择唯一的 `.ipa` 资产 `FluxDown-0.6.14-ios-sideload-unsigned.ipa`，不会误取 APK 或其他平台安装包。其 IPA 内部版本为 `0.6.14`、Build 为 `20261211.014156`，Bundle ID 为 `com.fluxdown.app`，最低系统为 iOS 26.1。
- `jinsb` 的 GitHub `releases/latest` 当前返回正式版标签 `2.6.0`（无 `v` 前缀），该 Release 只提供唯一的 `.ipa` 资产 `jinsb.ipa`，GitHub 自动附带的源码 zip / tar.gz 不是安装包。其 IPA 内部版本为 `2.6.0`、Build 为 `1`、Bundle ID 为 `com.34306.jinsb`；`Info.plist` 的部署目标为 iOS 26.5 并声明需要 `arm64e`，但作者 README 只声明支持 **iOS 27.0–27.2.1** 以及 27.0 beta 3 至 27.2 的测试版，脚本和表格采用作者声明的范围，不能仅凭部署目标推断其他系统可用。
- 全部九个文件均已被脚本实际下载；SHA-256 与 GitHub Release API 返回的资产摘要逐字节核对一致，详见 [SHA256SUMS](SHA256SUMS)。

### 校验值

<!-- SHA256SUMS:START -->
```text
69ae864a6e9595e2747b6a77ae70911cb90bab0b0a5c64865dcb3d4f445394e8  Awe.ipa
01daf3bec071e8684c18cc034660e96981f3e47d2a205b8522a9e3040d96c39a  Facet_0.4.12.ipa
28d6c14b1b4ad4575e42bf7e7920d313561b08a51f7a16478dbf58d31486979d  Orca-iOS-v0.2.1-unsigned.ipa
2caf0bba9ecd9a8ae87b4b58f1f985398efcf00108b3e419da47bf7068d5128a  GestaltX_1.2.4.ipa
3b75ba9a8648f979f6c32844c1c357cc1a65bd28c6f99c975c1eb6b6003932e7  WCLab_2.0.6.ipa
944faf2427878e3bcefd4547c8ec4c5ccbfcf08ccfe42248ad0f21313cf10dc4  lara-f2.ipa
8995739d26c456cc5271bc61083d810b9dd73970e2c07d964a8ec60789b3f2a3  HGhubX_3.10.4_ios.ipa
f414223fc3bb08125c27bebdc8a709e7c96c61e5297b6d62b5392a3defcb3851  FluxDown-0.6.14-ios-sideload-unsigned.ipa
b9745340e27287ef60cd2ee33fe0049e6d7ce77d8aedac6798bd087a0dce7824  jinsb.ipa
```
<!-- SHA256SUMS:END -->

## 签名前请先读

软件源中的 `appPermissions` 是给 Feather 展示的权限说明，不是自动签名配置。Feather 默认不会因为导入软件源就替你申请或应用这些权限。

### HGhubX：上游有地区下载/传播限制与非商业许可

HGhubX 是“纯壳”视频客户端，iOS 版内置 LGPL `MPVKit` 与原生 AVPlayer，不内置任何在线视频源；内容来自使用者自行导入的第三方插件或站点订阅，使用者需自行承担内容版权、合法合规与网络安全责任。IPA 的隐私用途说明只涉及相机（扫描局域网设备二维码以连接同步）和本地网络（发现并连接同一局域网内的其他 HGhubX 设备以传输视频源、同步记录和接力）。官方 iOS IPA 需自行签名安装；主二进制未嵌入 Entitlements，详情页只列出上述隐私权限。最低支持 iOS 15.0，官方说明 iOS 版不含画面增强与平衡音量。

**上游地区与许可限制：** 作者在 [README](https://github.com/zxsos/HGhubX/blob/v3.10.4/README.md) 顶部明确声明，**禁止在中国大陆地区下载、复制、分享、传播 HGhubX 及通过它获取的相关资源，也不得提供相关下载链接或传播服务**，该限制同样适用于安装包、更新包、镜像与转发；如不符合要求应停止获取、传播和使用。项目采用 [PolyForm Noncommercial License 1.0.0](https://github.com/zxsos/HGhubX/blob/v3.10.4/LICENSE)，仅限非商业用途，并附有七项使用须知与免责声明。本软件源只索引官方 Release 资产，不代替任何人判断其适用性；获取、传播或使用前请自行阅读并遵守上游条款与所在地法律。

### FluxDown：未签名侧载包、P2P 与遥测提示

FluxDown 是开源多协议下载管理器，iOS 完整版包含 BitTorrent、eD2K 与磁力链接等 P2P 能力，也支持连接远端主机并使用其插件/组件管理。官方 `FluxDown-0.6.14-ios-sideload-unsigned.ipa` 为未签名侧载包，Feather 需要使用你自己的 Apple ID 或证书重签；免费签名通常 7 天后过期，需要重新签名，或使用 AltStore / SideStore 自动续签。主二进制未嵌入 Entitlements；IPA 的隐私用途说明只涉及 Face ID（验证身份后显示 API 访问令牌）和本地网络（连接下载主机、NAS、服务器及已配对设备）。最低系统为 iOS 26.1，官方 App Store / TestFlight 版不包含 iOS 侧载完整版的 P2P 与插件/组件功能。

**使用提示：** 请只下载和分享你有权获取的内容，P2P 下载会连接其他节点，应遵守所在地版权法规及网络安全要求。FluxDown 采用 AGPL-3.0，其文档说明项目**并非零遥测**：匿名安装与每日活跃统计受 `analytics_enabled` 控制，默认开启的 CDN 加速网络会匿名共享节点测速数据（不含链接路径、文件名或账号信息），两项均可在设置中关闭。不要把 API 访问令牌或下载凭据交给不可信的应用。

### lara-f2：内核级安全研究工具，风险极高

`lara-f2` 不是普通的系统美化应用，而是使用内核读写的 ANE F2 安全研究工具。它属于 arm64e 应用，官方 Release 的 `lara-f2.ipa` 是未签名包，主二进制没有代码签名 Entitlements，`appPermissions` 为空；Feather 需要使用你自己的证书和 Bundle ID 重签。作者声明仅支持 **iOS 27.0–27.2.1**，并且需要与精确的 `hw.machine` 和 `kern.osversion` 匹配的签名配置；首次启动通常需联网从官方服务获取配置，未知或不完整的构建会失败关闭。

**严重风险：** 内核读写工具可能导致内核 panic、重启、数据损坏甚至设备无法恢复。当前版本针对 MTE 设备 `aned` panic 的修复只通过编译与静态验证，作者注明没有 MTE 硬件可供实测。仅限你本人拥有或已获明确授权的测试设备；使用前务必阅读上游 [README](https://github.com/Ping-2o/lara-f2/blob/v2.0.4-terminus/README.md) 的完整免责声明、[BUILD.md](https://github.com/Ping-2o/lara-f2/blob/v2.0.4-terminus/docs/BUILD.md) 的设备安全清单及 Release 原文。请先记录崩溃基线并备份数据；是否运行及后果由使用者自行承担。

### jinsb：内核读写注入工具，风险极高

`jinsb` 不是普通的系统美化应用，而是 34306 开发的 SpringBoard / 应用注入式插件工具箱。其源码显示它基于 terminus 的 ANE 内核读写原语打开内核会话并修改目标进程，可向 SpringBoard 或指定第三方应用注入内置插件和来自自定义源的脚本插件，也提供后台保持注入的开关（相关开关初始均为关闭）。官方 Release 只提供 `jinsb.ipa`。

**兼容范围与签名要求：** 作者在 [README](https://github.com/34306/jinsb/blob/2.6.0/README.md) 声明仅支持 **iOS 27.0–27.2.1** 以及 27.0 beta 3 至 27.2 的测试版，并明确说明 **jinsb 无法在 LiveContainer 中工作**（LiveContainer 会把 App 转成 arm64），必须使用保留 arm64e 的签名工具直接安装 IPA。官方 IPA 的 `Info.plist` 虽写有 `MinimumOSVersion = 26.5`，但这不代表 iOS 26.5–26.x 可用。主二进制是同时包含 arm64e 与 arm64e.x1 两个切片的胖二进制，两个切片均没有 `LC_CODE_SIGNATURE`，因此没有代码签名 Entitlements；`appPermissions` 只列出 IPA 声明的本地网络隐私用途（从局域网中的电脑读取插件源）。Feather 需要使用你自己的证书和 Bundle ID 重签，并确保签名工具保留 arm64e。

**严重风险：** 该工具依赖内核读写与会话式注入，上游界面也提示每次启动注入都可能失败或重启 iPhone，SpringBoard 崩溃会被记录并可能由插件引起。内核读写可能导致内核 panic、重启、数据损坏甚至设备无法恢复；若开启后台保持开关，自动重新注入可能在你未操作时再次执行同样的高风险流程。仅限你本人拥有或已获明确授权的测试设备；使用前请先备份数据并完整阅读上游 [README](https://github.com/34306/jinsb/blob/2.6.0/README.md) 的注入、保持运行（Keeping the tweaks running）与许可说明，是否使用及后果由使用者自行承担。

**许可：** 上游 README 的 Licence 段说明 terminus 采用 GPL-3.0，第三方组件与插件源码保留各自许可证（例如 `jinsb/Cylinder` 来自 ios-cylinder，为 AGPL-3.0；Lua 与 Cylinder / Cylinder Reborn 的效果脚本为 MIT）；官方 IPA 内附有对应的许可证文本。本软件源只索引官方 Release 资产，不对 IPA 作任何修改。

### GestaltX：必须配置共享 App Group

作者明确要求：签名所用的证书及描述文件必须提供至少一个可用的 App Group；主应用和内置 `GestaltXShare` 分享扩展必须签入至少一个**相同的可用 App Group**，重签时必须保留分享扩展。官方 IPA 的主应用与扩展都带有 `com.apple.security.application-groups`，值为 `group.com.huami.gestultx`。

Feather 的 GitHub 官方源码中，软件源的权限数据仅用于详情页展示；默认签名选项也不会自动开启 Entitlements 合并。若使用 Feather 签名，请自行确认证书、描述文件和签名设置确实为主应用及扩展配置了相同的可用 Group。若你的证书没有可用的 App Group，请改用具备该权限的签名方式；否则 GestaltX 的相关功能不可用或可能异常。该应用会修改系统缓存，请先备份并仅在已授权设备上使用。

### Orca iOS：用量小组件需要 App Group

作者在 v0.2.1 更新说明中注明，新增的主屏幕用量小组件需要**签名者**提供 App Group。未配置时不应把该小组件视为可用；其余功能需要搭配桌面端 Orca 使用。

### WCLab：请使用 `.ipa`，不要使用 `.tipa`

WCLab 的 `.ipa` 是给侧载签名工具重签的版本，默认 `hotd0g` 通道无需 App Group，但依赖设备上可用的 iCloud Drive；备用的 `worse_query` 通道才需要可用 App Group。官方 `.tipa` 由 TrollStore 使用，Feather 应下载本软件源收录的 `.ipa`。修改实验缓存前请完全退出微信并备份，风险由使用者自行承担。

### Awe、Facet

- **Awe** 是第三方抖音客户端，需要 iOS 26+，部分互动需要登录抖音，存在账号风控风险，请自行评估。
- **Facet** v0.4.5 无需 App Group 或配对文件；自签名时请确保 App 的 Bundle ID 与描述文件允许的 App ID 匹配，或使用通配描述文件。作者当前只支持 iOS/iPadOS 27.0–27.2.1。

## 文件结构

```text
.
├── repo.json          # Feather 读取的 AltStore 风格软件源（标准 UTF-8 JSON）
├── icons/
│   ├── source.png     # 软件源图标
│   ├── awe.png
│   ├── facet.png
│   ├── orca-ios.png
│   ├── gestaltx.png
│   ├── lara-f2.png
│   ├── hghubx.png
│   ├── fluxdown.png
│   ├── jinsb.png
│   └── wclab.png      # 各应用官方图标，来自对应仓库的正式版
├── scripts/
│   └── update_source.py   # 检查并更新版本、元数据、校验清单与 README
├── .github/
│   └── workflows/
│       └── update-source.yml   # 每小时自动运行一次
├── SHA256SUMS         # 九个官方 IPA 的 SHA-256
└── README.md
```

`repo.json` 同时提供 `versions` 数组与 Feather 兼容的顶层 `version` / `versionDate` / `size` / `downloadURL`，并填写了实际的版本号、Build 号、更新说明、隐私用途说明和已探测到的签名 Entitlements。应用图标来自对应仓库的正式版（lara-f2 使用仓库的 `lara.png`，仅做了无损压缩；HGhubX 使用官方 iOS `AppIcon-512@2x.png`；FluxDown 使用上游仓库的 `assets/logo/macos/app_icon_1024.png`；jinsb 使用上游仓库的 `jinsb/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png`）；除 Awe 使用 256×256 原图外均为 1024×1024，软件源图标为本项目自绘。

## 自动更新

[update-source workflow](.github/workflows/update-source.yml) **每小时**自动运行一次，在每个整点触发（北京时间与 UTC 均为整点），即 UTC cron `0 * * * *`。GitHub 的定时任务按 UTC 计算，实际触发可能因平台负载稍有延迟；这是每小时一次的计划检查，不是实时监听。也可以在 Actions 页面手动运行 `workflow_dispatch`。

[update_source.py](scripts/update_source.py) 只使用 Python 标准库，执行流程如下：

1. 通过 GitHub API 查询九个仓库（分别属于 `huami1314`、`Ping-2o`、`zxsos`、`zerx-lab` 与 `34306`）的 `releases/latest`，只接受非草稿、非预发布的正式版。
2. 每个仓库选择一个已上传的 `.ipa`（明确排除 `.tipa`）；若同名候选不唯一或缺失则报错退出，不猜测版本。
3. 将 IPA 下载到系统临时目录并校验文件大小、下载内容的 SHA-256 与 GitHub API 的 `digest`。
4. 直接从 IPA 的 `Info.plist`、主二进制（包括胖二进制的各个架构切片）和扩展中读取真实 Bundle ID、版本、Build、发布时间、大小、隐私用途与 Entitlements，并更新 `repo.json`、`SHA256SUMS` 和 README 的自动生成区块。
5. 只有全部九个仓库都成功后才写文件；有变化时由 workflow 以 `github-actions[bot]` 身份提交并推送，GitHub Pages 随后自动发布。没有变化时不产生空提交，下载的 IPA 也不会进入仓库。

保留人工维护内容的边界：每次脚本保留已有应用名称、简介、颜色、图标和签名注意事项；仅当版本变化时，用上游 Release 正文生成新的更新说明。README 中的系统要求、App Group、地区限制与许可注意事项属于人工整理，**上游发布新版本后仍应检查这些要求是否变化**。本地可用 Python 3.10+ 运行 `python scripts/update_source.py`；设置 `GITHUB_TOKEN` 可避免共享 IP 的匿名 API 限流，仓库 Actions 会自动使用内置令牌。

## 声明

本软件源与 Apple、Feather、抖音、微信、Orca、Ping-2o、zxsos、zerx-lab、34306 及各上游作者均无隶属或背书关系。应用及其图标、商标和代码的权利归各自权利人所有，适用各仓库的许可证；请遵守所在地法律及相应服务条款。本软件源只提供索引和校验信息，不保证第三方应用或系统修改工具的可用性、安全性或账号安全，尤其不保证 lara-f2、jinsb 等内核级工具不会导致设备崩溃、重启或数据损坏。HGhubX 的使用还受上游 README 的地区下载/传播限制与非商业许可约束；FluxDown 的下载与分享行为须遵守版权及 P2P 相关法律，请在使用、分享或传播前自行阅读并遵守。
