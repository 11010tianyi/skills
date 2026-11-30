# 国内三大网盘连接 Skill

把 2026-11-30 一天连通 115、阿里云盘、百度网盘的曲折沉淀成一个可复用的 skill。官方路线三家全死了，靠的都是“邪修”绕路：115 走 cookie + 开源 115driver，阿里云盘走用户网页版 refresh_token 直连个人 API，百度默认走 BDUSS cookie，备选走 oob 手动换 token 的 OAuth 全流程。

## 三家路线一览

- **115**：官方开放平台 2026-08-09 起停申。走 cookie + 115driver v1.3.5 扫码登录，cookie 长期有效，改密码或别处退出才失效。webapi 经常断连，失败要重试，别当成目录不存在。
- **阿里云盘**：官方 OAuth 自 2025-07-01 起停申个人开发者。走用户网页版 refresh_token 直连 `api.aliyundrive.com` 个人 API（别走 `openapi.alipan.com`）。access_token 2 小时自动续，refresh_token 每次轮换后回写文件。
- **百度网盘**：默认 BDUSS 路线。用浏览器 Cookie 面板取 BDUSS，调 xpan/file 接口列目录，没有 30 天过期、没有每小时 10 次限制。备选 OAuth 路线：oob 拿 code、控制台 fetch 换 token，access_token 30 天、refresh_token 10 年，但流程里全是坑（托管换 token 两次被拒、几百次重复请求触发安全策略、截图抄 token 会抄错、控制台里没有 `copy()`），详见 `references/baidu-netdisk.md`。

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
```

## 怎么用

- 连某个盘之前先读 `SKILL.md` 里对应那节，再读 `references/` 里对应的详细文件。
- 每个盘连通后先跑一次实测（用户信息 + 根目录列表），核对无误再开始遍历。
- 遍历完按 `SKILL.md` 里“Build the README index”一节生成 README 索引：本地一份、Google Drive 一份，盘里有空间再写回盘根目录（百度盘已满，只留本地 + Drive）。

## 验证状态

- 三条路线 2026-11-30 全部实测走通：115 根目录列出、阿里 userinfo + list 200、百度 uinfo errno 0 且 BDUSS 列目录 errno 0。
- 百度 OAuth 备选路线同样走通，但托管授权流程换出的 token 两次被拒（原因未明），已记在 `references/baidu-netdisk.md` 里。
