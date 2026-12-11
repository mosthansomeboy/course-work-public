# 课程作业归档

网络空间安全专业本科课程作业合集，含实验代码、实验报告、结果截图与课程笔记。

**在线作品集**：[mosthansomeboy.github.io/portfolio](https://mosthansomeboy.github.io/portfolio/) — 项目、经历与技术栈的单页展示，源码在 [`portfolio`](https://github.com/mosthansomeboy/portfolio) 仓库。

**面向学弟学妹参考学习**：欢迎阅读、对照、复现。请勿直接复制提交——课程作业的评分意义在于自己动手，直接抄写通常也能被看出来。

## 目录导览

### 2026 春夏课程作业

| 课程 | 内容 | 关键文件 |
| --- | --- | --- |
| 计算机网络 | 6 个实验：Windows 网络配置与诊断、局域网组网（Packet Tracer）、子网划分、IP 报文捕获与 AI 辅助分析、TCP 报文分析、DNS/HTTP/DHCP 协议 | 各实验 `.docx` / `.pdf` 报告、`*.topo` 拓扑、`.pcapng` 抓包 |
| 计算机组成原理 | 实验一至四：运算器、存储器、控制器等 | `计组实验一.pdf` 等 |
| 密码学 | 4 个实验：维吉尼亚密码破解、DES 与工作模式、DH 密钥交换变形、加密通信综合实验 | `实验三/helloi2.py`、`实验四/thelastwork/chat.py` |
| 数学建模 | 上机作业与建模代码 | `mathjianmo/`、`smoke_strategy.py` |
| Python 程序设计 | 实验 1–3 + 期末大作业（中文文本情感分析系统） | `期末大作业.../pythonfinalbigwork/helllo.py` |
| 网络安全工程认知实践 | 行业人才能力要求与知识体系资料 | 4 份 PDF / PPTX |
| 网络安全实践 | Pikachu 靶场 16 组 Web 漏洞实验（45 个实验内容），含完整报告与 8 份实践日志 | `网络安全实践/README.md`、报告与日志 `.docx` |
| 网安法律法规 | 案例材料 | `网络安全法律法规案例.ppt` |

### 2026 秋冬课程作业

| 课程 | 内容 | 关键文件 |
| --- | --- | --- |
| 编译原理 | MiniC 子集编译器（DFA 词法 + 递归下降语法 + AST + 符号表）+ 文法分析笔记 | 独立仓库 `minic-compiler`；本仓库含 LL(1)、算符优先与 LR 分析笔记 |
| 自然语言处理 | 上机一：CRF 中文分词与词性标注、NER；上机二：Transformer 机器翻译；上机三：预训练模型微调与下游任务（BERT 情感分类 / T5 文本摘要） | 独立仓库 `nlp-labs`；本仓库含 `12.10上机/` |
| 大数据分析与安全 | 实验一：数据脱敏与 k-匿名（泛化寻优、l-多样性、t-接近性）；实验二：数据库水印与所有权追踪 | 独立仓库 `privacy-anonymization`；本仓库含 `实验2/` |
| 微信小程序 | 实验 1–8：九九乘法表、求和、猜数字、音乐播放器、Video 播放器、天气预报、拍照、数据缓存；课程项目：个人简历小程序 | `实验1-九九乘法表/` 等；课程项目见 `个人简历/` |
| 网络安全 | 网络与系统安全课程综合测试（试卷 + 答案） | `网络与系统安全课程综合测试（试卷+答案）.docx` |
| 并行程序设计 | 多核编程技术、文献阅读与综述报告 | `2多核编程技术/`、`文献阅读/` |
| 大学生创新创业通识课 | 商业计划书 | `商业计划书/` |
| 大学生创业实践 | 智付校园项目申报与调研 | `智付校园申报表.docx` |
| 毛概作业 | 课程视频 | 未入库（见下方说明） |

### 其他

- `windows实践（挂科）`：网络空间安全运维实践报告（含详细日志）
- `证书`：获奖证书扫描件
- `代码雨`：字符雨动画小脚本

## 未入库内容说明

以下内容因体积原因未上传，需要时可通过其他方式获取：

| 类型 | 具体内容 | 原因 |
| --- | --- | --- |
| 视频 | 毛概作业 `11月7日.mp4`（861 MB） | 超出仓库容量合理范围 |
| 安装包 | eNSP、VirtualBox、Wireshark 安装程序（合计约 710 MB） | 官方渠道可下载 |
| 模型权重 | NLP 训练的 `model_best.pt`（约 113 MB） | 可自行训练复现 |
| 预训练模型 | `12.10上机/nlp_lab/models/` 下 BERT-base、BERT-sentiment、T5-summary、mT5-base（合计约 3.2 GB） | 均为公开模型，HuggingFace 可直接下载 |
| 独立项目 | `拾光圣诞/`（three.js + MediaPipe 圣诞树，含 28 MB wasm）、`帧率优化/`（Windows 游戏优化脚本） | 非课程作业，单独维护，已在 `.gitignore` 排除 |
| 原始语料 | 人民日报标注语料 `pfr_raw`、NER 语料 `pd_ner`（约 68 MB） | 公开数据集，可从源头下载 |
| 大压缩包 | NLP 作业包 108 MB | 体积过大（网络安全实践的报告与日志已入库） |

## 相关仓库

课程中完成度较高的项目已拆分为独立仓库，带完整 README：

- [`minic-compiler`](https://github.com/mosthansomeboy/minic-compiler) — MiniC 子集编译器
- [`nlp-labs`](https://github.com/mosthansomeboy/nlp-labs) — NLP 三组实验
- [`crypto-chat`](https://github.com/mosthansomeboy/crypto-chat) — 加密通信程序
- [`privacy-anonymization`](https://github.com/mosthansomeboy/privacy-anonymization) — k-匿名数据脱敏
- [`diet-notebook`](https://github.com/mosthansomeboy/diet-notebook) — 食卡日记小程序

## 复现提示

各实验的运行环境与依赖写在对应报告的开头。常见环境：

- Python 实验：`pip install -r requirements.txt` 或按报告手动安装（numpy / pandas / scikit-learn / gensim / torch / pycryptodome）
- 网络实验：Packet Tracer 打开 `.topo` 文件，Wireshark 打开 `.pcapng`
- 小程序实验：微信开发者工具导入对应目录，AppID 填测试号即可

## 使用说明

- 个人学习、课程参考可自由阅读与借鉴思路
- 引用代码片段时请注明来源
- 请勿整份复制提交，这既违反学术规范，也失去练习意义
