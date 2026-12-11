# 随手拍小程序

课程作业：调用摄像头拍照，并浏览照片。

## 功能

- **拍照页**：`camera` 组件实时取景，支持闪光灯开关、前后镜头切换、三分线构图辅助
- **照片墙**：三列网格浏览，点击全屏预览（可左右滑动切换），长按照片可删除
- **本地持久化**：照片写入小程序用户目录（`USER_DATA_PATH`），重启后依然可见

## 运行方式

1. 打开「微信开发者工具」→ 导入项目
2. 目录选择本文件夹，AppID 选择「测试号」（项目内已填 `touristappid`）
3. 点击编译。真机预览需在手机上授权摄像头；开发者工具里可直接用模拟摄像头拍照

## 目录结构

```text
拍照/
├── app.js                  # 照片持久化与索引管理
├── app.json                # 页面注册、tabBar、相机权限声明
├── app.wxss                # 全局样式
├── project.config.json     # 开发者工具配置
├── sitemap.json
└── pages/
    ├── camera/             # 拍照页
    │   ├── camera.js       # wx.createCameraContext() 拍照
    │   ├── camera.wxml     # camera 组件 + 快门
    │   ├── camera.wxss
    │   └── camera.json
    └── album/              # 照片墙
        ├── album.js        # wx.previewImage() 预览、删除
        ├── album.wxml
        ├── album.wxss
        └── album.json
```

## 简答题要点

**1. 调用摄像头拍照**

页面内放置 `camera` 组件取景，通过 `wx.createCameraContext()` 拿到相机上下文，调用 `takePhoto()` 得到临时文件路径：

```javascript
const ctx = wx.createCameraContext()
ctx.takePhoto({
  quality: 'high',
  success: (res) => {
    // res.tempImagePath 为照片临时路径
  }
})
```

需要在 `app.json` 中声明权限：

```json
"permission": {
  "scope.camera": { "desc": "用于调用摄像头拍摄照片" }
}
```

相机被拒绝时监听 `binderror`，引导用户 `wx.openSetting()` 重新授权。

**2. 浏览照片**

- 列表页用 `image` 组件展示缩略图（`mode="aspectFill"` 保证格子不变形）
- 点击后调用 `wx.previewImage()` 进入原生全屏预览，支持左右滑动、双指缩放：

```javascript
wx.previewImage({
  current: urls[index],   // 当前展示的那张
  urls                    // 全部图片路径，决定滑动顺序
})
```

**3. 关键细节：临时路径会失效**

`takePhoto` 返回的是 `http://tmp/...` 临时文件，小程序重启后即被清理。所以拍完立刻用 `FileSystemManager.copyFileSync` 复制到 `wx.env.USER_DATA_PATH`，只把路径存进 Storage，浏览和删除都基于这份持久化文件。
