# CWCL 出版与排版标准规范（CWCL Editorial & Design Standard v1.0）

**适用仓库**：`[https://github.com/evolxd/CWCL](https://github.com/evolxd/CWCL)`（GitHub Pages: `[https://evolxd.github.io/CWCL/](https://evolxd.github.io/CWCL/)`）
**作者署名**：Patrick Yang
**定位**：比较文明史、制度经济学、公共神学与社会工程深度长文数字出版标准

---

## 一、 视觉与美学基因（Paper-First Editorial System）

1. **纸质思想期刊美学（Paper-First Aesthetic）**
   * **页面背景（Paper Canvas）**：`#FAF8F5`（暖米白纸张底色，避免纯白刺眼）
   * **卡片/声明框底色（Card Surface）**：`#F2EFE9`（浅亚麻灰）
   * **正文主色（Ink Primary）**：`#1E293B`（深炭灰）
   * **次要元数据/注释色（Ink Muted）**：`#475569`（石板灰）
   * **主强调色（Accent Navy）**：`#1E3A8A`（学院深蓝，用于分类标签、进度条、关键链接）
   * **警示/反差对比色（Accent Crimson）**：`#991B1B`（暗朱红，仅用于制度病灶/高成本弊端对比卡片）
   * **分割线边框（Subtle Border）**：`#E2DDD5`

2. **字体与阅读人体工学（Typography & Ergonomics）**
   * **标题字体（Serif）**：`"Noto Serif SC", "Songti SC", Georgia, serif`
   * **正文字体（Sans-Serif）**：`-apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", "Inter", sans-serif`
   * **正文字号与行高**：桌面端 `17px` / 移动端 `16px`，行高严格锁定 `1.85`，段落底部间距 `1.45em`。
   * **黄金阅读栏宽**：正文容器最大宽度锁定 `720px`（`max-width: 720px; margin: 0 auto;`）。

---

## 二、 写作与信源铁律（Epistemic & Journalistic Discipline）

1. **信源与观点边界声明框（Epistemic Boundary Box）**：正文第一段前必须置顶声明，明确界定哪些事实与数据来自公开媒体或学术机构，哪些制度归因与破局推演属于作者 Patrick Yang 的个人推演。
2. **零文学虚构红线（Zero Fabrication）**：严禁为了渲染气氛而编造具体时间、地点、人物的虚构场景，所有现实切片必须标注真实出处（如 CBC News、Vancouver Sun、UCSF 等）。
3. **引文卡片化（Source-Badged Blockquotes）**：引用外部媒体或审计数据时，统一使用 `<blockquote class="fact-quote">` 配合 `<div class="source-badge">`。
4. **结构化对比模块**：涉及制度对比时优先使用双栏卡片（`.ledger-grid`）或要点列表（`.pillar-list`）。

---

## 三、 技术架构与母版参考

* **单文件自包含 HTML**：不依赖 Jekyll 或外部 CSS 框架，所有样式与进度条 JS 内联在单个 `.html` 文件中，编码必须为 **UTF-8 无 BOM**。
* **标准母版文件**：新建文章时，可直接复制仓库中的 `cold-ledger.html` 或 `civilization-os.html` 作为 HTML 母版替换正文即可。