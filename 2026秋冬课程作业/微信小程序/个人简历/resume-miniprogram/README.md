# 苏某某 · 个人简历小程序

一个用于微信内展示与转发个人简历的原生小程序，共 4 个页面，不依赖任何第三方 UI 库。

## 运行方式

1. 打开微信开发者工具，选择「导入项目」，目录指向本文件夹 `resume-miniprogram`。
2. AppID 可填测试号（`touristappid`），或替换成自己的小程序 AppID。
3. 基础库建议 3.5.5 及以上；编译后即可在模拟器预览，扫码可在真机运行。

## 目录结构

```
resume-miniprogram/
├─ app.js                    全局入口，计算状态栏/导航栏/安全区尺寸
├─ app.json                  页面路由、窗口样式、tabBar
├─ app.wxss                  设计变量与通用样式（卡片、标签、按钮）
├─ project.config.json       开发者工具工程配置
├─ sitemap.json              搜索索引配置
├─ images/                   tabBar 图标与名片二维码
├─ utils/
│  ├─ resume.js              简历数据唯一出口
│  └─ format.wxs             视图层纯函数（熟练度分级等）
├─ components/
│  └─ section-card/          通用分组卡片自定义组件
└─ pages/
   ├─ index/                 首页：自定义导航、轮播亮点、数据卡、快捷入口
   ├─ experience/            经历页：分段选项卡、时间轴、模板复用
   ├─ skills/                技能页：canvas 雷达图、进度条、开关
   └─ contact/               联系页：名片卡、表单、滑块、二维码
```

## 使用的内置组件

view / text / image / button / swiper+swiper-item / scroll-view / navigator /
progress / icon / canvas(2d) / form / input / textarea / picker / radio-group /
radio / checkbox-group / checkbox / switch / slider / block(template) / wxs

## 更换简历内容

只修改 `utils/resume.js` 中的 `profile`、`experience`、`skills` 等字段即可，页面无需改动；
如需换配色，改 `app.wxss` 顶部的 CSS 变量。

## 说明

- 页面尺寸使用 rpx，750rpx = 屏幕宽度，适配不同机型。
- 表单仅写入本地 `storage` 模拟投递记录，未接后端；接入时替换 `pages/contact/contact.js` 中 `handleSubmit` 的存储逻辑即可。
- `images/qrcode.png` 由 `../tools/gen_assets.py` 生成（MECARD 格式，扫码可存联系人）。
