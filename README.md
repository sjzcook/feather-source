# huami1314 应用源（Feather / AltStore）

这是一个**非官方**软件源，只整理并校验 [huami1314](https://github.com/huami1314) 的五个仓库当前最新正式版 Release 中的 IPA。安装包直接指向对应 GitHub Release 的官方资产；本软件源不托管、不修改、也不代替你签名任何 IPA。

## 在 Feather 中导入

复制下面的软件源地址，在 Feather 的「Sources / 软件源」中点击右上角 `+`，粘贴后保存：

```text
https://sjzcook.github.io/huami1314-feather-source/repo.json
```

备用地址（GitHub Raw）：

```text
https://raw.githubusercontent.com/sjzcook/huami1314-feather-source/main/repo.json
```

导入后应能看到 5 个应用。点击下载会从上游 GitHub Release 获取对应 IPA，随后仍按 Feather 的正常流程使用你自己的证书签名并安装。

## 当前收录

核对日期：2026-12-30（Asia/Shanghai）。每个应用只列出最新正式版的 IPA；`.tipa` 为 TrollStore 伪签包，不适用于 Feather 重签，因此未收录。

| 应用 | Bundle ID | 版本（Build） | IPA 大小 | Release 发布时间（UTC） | 上游说明的系统要求 |
| --- | --- | --- | ---: | --- | --- |
| [Awe](https://github.com/huami1314/Awe/releases/tag/v1.1.2) | `com.huami.awe` | 1.1.2（4） | 8,297,361 字节 | 2026-12-28 13:51:04 | iOS 26+ |
| [Facet](https://github.com/huami1314/Facet/releases/tag/v0.4.5) | `com.huami.facet` | 0.4.5（7） | 4,176,267 字节 | 2026-12-29 18:09:42 | iOS/iPadOS 27.0–27.2.1 |
| [Orca iOS](https://github.com/huami1314/orca-ios/releases/tag/v0.2.1) | `com.thm.orcaios` | 0.2.1（13） | 20,966,216 字节 | 2026-12-26 16:23:01 | iOS 26+ |
| [GestaltX](https://github.com/huami1314/GestaltX/releases/tag/v1.2.4) | `com.huami.gestultx` | 1.2.4（12230121） | 7,142,403 字节 | 2026-12-22 17:32:00 | iOS/iPadOS 26.0+，上游声明适配至 27.4 beta |
| [WCLab](https://github.com/huami1314/WCLab/releases/tag/v2.0.5) | `com.huami.wclab` | 2.0.5（12161641） | 1,152,643 字节 | 2026-12-16 08:43:18 | iOS 16.0+ |

说明：

- Bundle ID、版本、Build 来自各 IPA 的实际 `Info.plist`，不是根据仓库 README 的徽章推测。
- Facet 的 IPA `Info.plist` 写有 `MinimumOSVersion = 16.0`，但作者在 v0.4.5 的更新日志中明确写明当前仅支持 **iOS/iPadOS 27.0–27.2.1**。软件源采用作者声明的支持范围，不要仅因安装包能安装就假定所有功能可用。
- GestaltX 的 Bundle ID 拼写 `gestultx` 来自官方 IPA，未作修改。
- 五个文件均已实际下载；SHA-256 与 GitHub Release API 返回的资产摘要逐字节核对一致，详见 [SHA256SUMS](SHA256SUMS)。

### 校验值

```text
69ae864a6e9595e2747b6a77ae70911cb90bab0b0a5c64865dcb3d4f445394e8  Awe.ipa
b52af33f8980b2138bc0c3aee902b8ee2f71934b77ed73f63bcc8fd2e861d2e0  Facet_0.4.5.ipa
28d6c14b1b4ad4575e42bf7e7920d313561b08a51f7a16478dbf58d31486979d  Orca-iOS-v0.2.1-unsigned.ipa
2caf0bba9ecd9a8ae87b4b58f1f985398efcf00108b3e419da47bf7068d5128a  GestaltX_1.2.4.ipa
ae1d382f9bdc17d9e963eceb92f25a81b8b1e06cac899828ff07e2ae27fe8c4d  WCLab_2.0.5.ipa
```

## 签名前请先读

软件源中的 `appPermissions` 是给 Feather 展示的权限说明，不是自动签名配置。Feather 默认不会因为导入软件源就替你申请或应用这些权限。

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
│   └── wclab.png      # 各应用官方图标，来自对应仓库的正式版
├── SHA256SUMS         # 五个官方 IPA 的 SHA-256
└── README.md
```

`repo.json` 同时提供 `versions` 数组与 Feather 兼容的顶层 `version` / `versionDate` / `size` / `downloadURL`，并填写了实际的版本号、Build 号、更新说明、隐私用途说明和已探测到的签名 Entitlements。应用图标除 Awe 使用仓库提供的 256×256 原图外，均为 1024×1024；软件源图标为本项目自绘。

## 更新与声明

这是核对当日最新正式版的静态快照，不会自动跟随上游更新。上游若发布新版，需要重新核对资产、版本和摘要；发布到 `main` 分支后 GitHub Pages 会自动更新。

本软件源与 Apple、Feather、抖音、微信、Orca 及各上游作者均无隶属或背书关系。应用及其图标、商标和代码的权利归各自权利人所有，适用各仓库的许可证；请遵守所在地法律及相应服务条款。本软件源只提供索引和校验信息，不保证第三方应用或系统修改工具的可用性、安全性或账号安全。
