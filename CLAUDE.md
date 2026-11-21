# CWCL 仓库自动化协作约束

在 `evolxd/CWCL` 仓库中创建或修改任何文章 HTML 时，必须严格遵守 `CWCL-STANDARD.md` v1.0：
1. **模板继承**：所有新文章必须复用 `cold-ledger.html` 的完整内联 CSS（`--bg-paper: #FAF8F5`、`max-width: 720px`、顶部 `#progress-bar`），禁止引入外部 CSS 框架。
2. **新闻实证铁律**：
   - 正文前必须包含 `<div class="epistemic-box">`（信源与观点边界声明框）。
   - 所有事实与数据引用必须包裹在 `<blockquote class="fact-quote">` 中，并附带 `<div class="source-badge">` 注明媒体或机构出处。
   - 严禁编造无具体出处的文学化虚构场景。
3. **编码规范**：所有文件必须以 UTF-8 无 BOM 格式保存。
4. **交付前自检**：生成文件后必须运行 `powershell -ExecutionPolicy Bypass -File .\validate-cwcl.ps1` 验证通过后方可提交。