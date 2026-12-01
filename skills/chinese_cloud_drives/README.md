# 国内网盘 + OneDrive + 坚果云 + Google Drive 连接 Skill

把 2026-11-30 一天连通 115、阿里云盘、百度网盘、OneDrive、坚果云、再到 2026-12-01 补上 Google Drive 索引的曲折沉淀成一个可复用的 skill。官方路线几家全死了，靠的都是“邪修”绕路：115 走 cookie + 开源 115driver，阿里云盘走用户网页版 refresh_token 直连个人 API，百度默认走 BDUSS cookie，OneDrive 走 rclone + 微软 Graph 授权，坚果云走 WebDAV 应用密码，Google Drive 走 hatch_gws_cli 的 Drive API。

## 六家路线一览

- **115**：官方开放平台 2026-08-09 起停申。走 cookie + 115driver v1.3.5 扫码登录，cookie 长期有效，改密码或别处退出才失效。webapi 经常断连，失败要重试，别当成目录不存在。
- **阿里云盘**：官方 OAuth 自 2025-07-01 起停申个人开发者。走用户网页版 refresh_token 直连 `api.aliyundrive.com` 个人 API（别走 `openapi.alipan.com`）。access_token 2 小时自动续，refresh_token 每次轮换后回写文件。
- **百度网盘**：默认 BDUSS 路线。用浏览器 Cookie 面板取 BDUSS，调 xpan/file 接口列目录，没有 30 天过期、没有每小时 10 次限制。备选 OAuth 路线：oob 拿 code、控制台 fetch 换 token，access_token 30 天、refresh_token 10 年，但流程里全是坑（托管换 token 两次被拒、几百次重复请求触发安全策略、截图抄 token 会抄错、控制台里没有 `copy()`），详见 `references/baidu-netdisk.md`。
- **OneDrive**：Muse 内置 OAuth 被微软拒（`unauthorized_client`）。走 rclone 自带的微软客户端 + Graph 授权，默认只读（`Files.Read`）。换 token 必须带 rclone 内置的 client_secret（用公开的 obscure 算法解开），授权码几分钟就过期、拿到立刻换。改可写的方法：重新授权一次，把 scope 换成 `Files.ReadWrite`，换 token 后覆盖 rclone 配置里的 token，详见 `references/onedrive.md`。
- **坚果云**：走 WebDAV（`dav.jianguoyun.com/dav/`），账号 + 应用密码（用户在网页版安全设置里生成）。PROPFIND 必须用 curl，Python urllib 走出口代理会超时；Depth: infinity 不支持，只能一层层爬，深盘约 15 分钟。写入权限实测有：上传、新建文件夹、删除都行，但不能直接在根目录建文件，根目录下的顶层文件夹删不掉；README 按用户要求写进「我的坚果云」里。详见 `references/jianguoyun.md`。
- **Google Drive**：走 hatch_gws_cli 的 Drive API，读 + 写，授权已接通不用再配。递归遍历用 `custom.gdrive` 里的 walk.py，全盘 138 文件不到一分钟。上传默认进根目录，必须按用户规矩先放进规范的文件夹；六份网盘索引 README 统一放「网盘索引」文件夹。详见 `references/google-drive.md`。

## 隐私红线

- 所有凭证（cookie、refresh_token、access_token、SecretKey、BDUSS）只存在本地权限 600 的文件里，放在各网盘连接器目录下。
- 绝不写进 skill、文档、Notion、共享文件，也绝不在聊天里复述凭证原文。
- 找用户要 token 一律要文字版，不要截图（截图抄错一个字符 token 就作废）。
- SecretKey 不落盘，续期时再找用户要。

## 目录结构

```
chinese_cloud_drives/
  SKILL.md                  方法总纲（英文，按 skill 库规范）
  skill.yaml                skill 描述信息
  README.md                 本文件（中文概览）
  references/
    115.md                  115 详细路线
    aliyun-drive.md         阿里云盘详细路线
    baidu-netdisk.md        百度双路线详细步骤与坑
    onedrive.md             OneDrive 详细路线与只读改可写方法
    jianguoyun.md           坚果云 WebDAV 详细路线与写入限制
    google-drive.md         Google Drive 详细路线与归档规矩
```

## 怎么用

- 连某个盘之前先读 `SKILL.md` 里对应那节，再读 `references/` 里对应的详细文件。
- 每个盘连通后先跑一次实测（用户信息 + 根目录列表），核对无误再开始遍历。
- 遍历完按 `SKILL.md` 里“Build the README index”一节生成 README 索引：本地一份、Google Drive 一份，盘里有空间再写回盘根目录（百度盘已满，只留本地 + Drive）。

## 验证状态

- 六条路线 2026-11-30 至 2026-12-01 全部实测走通：115 根目录列出、阿里 userinfo + list 200、百度 uinfo errno 0 且 BDUSS 列目录 errno 0、OneDrive 换 token 成功且 `rclone lsd` 列出根目录（67 文件 / 610 MB）、坚果云 WebDAV 列目录成功且全量遍历完成（2690 文件 / 546 目录 / 4.7 GB）、Google Drive API 全量遍历完成（138 文件 / 32 目录 / 5.4 GB）。
- 百度 OAuth 备选路线同样走通，但托管授权流程换出的 token 两次被拒（原因未明），已记在 `references/baidu-netdisk.md` 里。
- OneDrive 默认只读，改可写的方法已记在 `references/onedrive.md` 里（重新授权换 scope），尚未实测执行过。
- 坚果云写入权限已实测（上传、新建、删除都通过），限制记在 `references/jianguoyun.md` 里；README 已写进「我的坚果云」文件夹。
