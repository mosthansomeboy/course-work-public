/**
 * 内置歌单数据
 *
 * 字段说明：
 * - id      唯一标识
 * - title   歌曲名（没有封面图时用它生成"字母唱片"）
 * - artist  歌手 / 来源
 * - color   唱片渐变色（[起始色, 结束色]）
 * - src     音频地址：
 *           1) 包内相对路径，如 '/assets/music/sunrise.mp3'（离线可播，推荐）
 *           2) https 音频直链（小程序不支持 http，需配置 downloadFile 合法域名）
 *           3) 运行时替换的成本地临时文件路径
 *
 * 【内置音乐在哪】
 * 就是 assets/music/ 目录下的 3 个 mp3 文件（sunrise / nightfall / ocean），
 * 已经打包进小程序，不联网也能播放。单个 40 秒、64kbps，用于演示与自测。
 *
 * 换成自己的音乐：
 * - 把 mp3 放进 assets/music/，改下面的 src 为 '/assets/music/你的文件名.mp3'
 *   注意：小程序主包上限 2MB、整包（含分包）上限 20MB，大文件建议放分包或走网络直链。
 * - 或者保留 src 为 https 直链，在页面「导入本地音乐」里临时加载手机文件。
 *
 * 【备用网络地址】若个别机型上包内路径播放异常，可临时把 src 换成下面这些直链：
 *   sunrise   -> https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3
 *   nightfall -> https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3
 *   ocean     -> https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3
 */
const playlist = [
  {
    id: 'demo-1',
    title: 'Sunrise',
    artist: '内置示例音频',
    color: ['#ff9a5a', '#ff5e8a'],
    src: '/assets/music/sunrise.mp3'
  },
  {
    id: 'demo-2',
    title: 'Nightfall',
    artist: '内置示例音频',
    color: ['#5f7cff', '#9b6cff'],
    src: '/assets/music/nightfall.mp3'
  },
  {
    id: 'demo-3',
    title: 'Ocean',
    artist: '内置示例音频',
    color: ['#22d3c5', '#3b82f6'],
    src: '/assets/music/ocean.mp3'
  }
];

module.exports = playlist;
