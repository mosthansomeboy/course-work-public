# 苏某某 · 个人简历微信小程序

一个用于微信内展示与转发个人简历的原生小程序，共 4 个页面，不依赖任何第三方 UI 库，全部使用微信内置组件实现。

## 快速开始

1. 打开微信开发者工具，选择「导入项目」，目录指向 `resume-miniprogram/`
2. AppID 可填测试号 `touristappid`，或替换成自己的小程序 AppID
3. 基础库建议 3.5.5 及以上，编译后即可在模拟器预览，扫码可在真机运行

详细说明见 [`resume-miniprogram/README.md`](resume-miniprogram/README.md)。

## 页面结构

| 页面 | 内容 |
| --- | --- |
| `index` | 首页：自定义导航、轮播亮点、数据卡、快捷入口 |
| `experience` | 经历页：分段选项卡、时间轴、模板复用 |
| `skills` | 技能页：canvas 雷达图、进度条、开关 |
| `contact` | 联系页：名片卡、表单、滑块、二维码 |

## 目录结构

```
├─ resume-miniprogram/          小程序工程
│  ├─ app.js / app.json / app.wxss
│  ├─ images/                   tabBar 图标与名片二维码
│  ├─ utils/
│  │  ├─ resume.js              简历数据唯一出口
│  │  └─ format.wxs             视图层纯函数
│  ├─ components/section-card/  通用分组卡片组件
│  └─ pages/                    index / experience / skills / contact
├─ shots/                       运行截图
├─ tools/                       截图与文档生成脚本
├─ photo.jpg                    证件照
└─ project.config.json          开发者工具工程配置
```

## 更换简历内容

所有简历数据集中在 `resume-miniprogram/utils/resume.js`，页面只读该文件。换人时只需修改这一个文件，无需改动页面逻辑。

> 仓库中的手机号已做脱敏处理（`138****0000`），本地使用请自行替换为真实号码。

## 技术要点

- 自定义导航栏，通过 `app.js` 计算状态栏、导航栏与安全区尺寸
- 使用 `wxs` 在视图层完成熟练度分级等纯函数计算，避免跨层通信开销
- `canvas 2d` 绘制技能雷达图
- 通用 `section-card` 自定义组件复用分组卡片样式
- 不引入任何第三方 UI 库
