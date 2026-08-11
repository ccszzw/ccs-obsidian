# 流浪动物防重复救助系统 — 小程序端

uni-app(Vue3)+ 微信小程序,一套代码同时包含普通用户端与管理员端。

## 技术栈

- uni-app 3.0.0-50204(Vue3)
- 微信小程序构建目标
- Vite 5

## 快速开始

```bash
npm install
npm run dev:mp-weixin     # 开发:监听编译
npm run build:mp-weixin   # 构建:输出到 dist/build/mp-weixin
```

用微信开发者工具「导入项目」选择 `dist/build/mp-weixin` 目录即可运行。

> 注意:小程序 request 的合法域名默认需在小程序后台配置,开发期在开发者工具中勾选
> 「不校验合法域名」;后端地址统一在 `src/config.js` 的 `BASE_URL` 配置
> (本地联调默认 `http://127.0.0.1:8000`,内网穿透/线上改此处即可)。

## 页面结构

| 页面 | 说明 |
| --- | --- |
| `pages/index/index` | 首页:附近留言地图 + 列表(距离、AI 状态徽标) |
| `pages/publish/publish` | 发布:多图/视频选择上传、GPS 自动定位 + 地图选点、发布后 AI 重复提示 |
| `pages/detail/detail` | 详情:图片/视频、AI 相似留言展示、评论、删除本人留言 |
| `pages/mine/mine` | 我的:资料、我的留言、管理员入口 |
| `pages/admin/home` | 管理员工作台(角色校验) |
| `pages/admin/audit` | 审核工作台:AI 重复提醒 → 合并 / 忽略 |
| `pages/admin/messages` | 留言搜索、删除 |
| `pages/admin/comments` | 评论列表、屏蔽 / 取消屏蔽 |
| `pages/admin/users` | 用户列表、禁言 / 解禁 |

## 登录与角色

- 打开小程序自动 `uni.login` → 后端换 token 存本地
- 「我的」页根据 `/api/auth/me` 返回的 `role` 决定是否显示管理员入口
- 开发期用后端 `POST /api/auth/dev-login` 可快速获得 admin 账号

## API 封装

| 文件 | 说明 |
| --- | --- |
| `src/api/request.js` | 请求封装(自动带 token)、文件上传 |
| `src/api/auth.js` | 微信登录、当前用户 |
| `src/api/message.js` | 留言、我的留言、删除、AI 重复查询 |
| `src/api/comment.js` | 评论 |
| `src/api/admin.js` | 管理端全部操作 |

## 目录结构

```
src/
├── pages/             # 业务页面(用户端 + admin/ 管理端)
├── api/               # 接口封装
├── utils/             # 登录态、时间/距离格式化
├── static/            # 静态资源
├── pages.json         # 页面与 tabBar 配置
├── manifest.json      # 应用配置(小程序 appid)
└── uni.scss           # 全局样式变量
```
