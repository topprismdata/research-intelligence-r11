# ROI R12 · Design A8 Review

## 结论与范围

A8 是 A7 的独立候选副本。本轮只调整 A7 的 Design A 展示适配器 `<script>` 块；没有修改数据脚本、基础脚本、静态样式、R12 数据、权限、业务判断、模式隔离或冻结工件。

- A7 baseline SHA-256: `b73d2de55ace80114911cd886562cf15f28c1565b45aa342b6966dce7918a101`
- A8 SHA-256: `e06d3c91b05f25be2831def6ddabad82f0d944f77c6f6bbc5535a1ab8175f354`
- Browser: Chromium 144.0.7559.96 / Playwright Python
- Entry: `page.set_content(actual HTML bytes)`；HTTP(S) 外部请求被拦截
- Viewports: 1440×900, 1024×768, 390×844
- Same test script for RED and GREEN: `check_a8.py`
- RED: A7 `7/15` PASS_REPORTED, `8/15` FAIL_REPORTED
- GREEN: A8 `15/15` PASS_REPORTED, `0/15` FAIL_REPORTED

本结果是开发者本地测试记录，不是独立复核或正式验收。没有在本轮执行 `file://` 导航门禁。

## 1. A7 → A8 改动

### P2：滚动恢复不再被焦点动作覆盖

A7 的 `A_back()` 恢复 `#body.scrollTop` 和 `#a-table-wrap.scrollTop` 后调用 `A_focus(e)`；若源行被判为不可见，`A_focus()` 会执行 `scrollIntoView({block:'nearest'})`，覆盖刚恢复的滚动位置。

A8 将返回路径改为：
1. 先重新渲染列表，再恢复 body/table 两个滚动位置。
2. 若源行在列表视口内、未被 sticky thead 遮挡且焦点环边界完整，则直接 `focus({preventScroll:true})`。
3. 否则按顺序寻找可见搜索框、首个完整可见行、当前记录预览的“打开完整证据”按钮；最后才回退到标题。
4. 返回路径不调用 `scrollIntoView`；测试对 `Element.prototype.scrollIntoView` 做调用计数，返回后必须为0。

关键 RED/GREEN：
- 1440×900，body/table `118/930`：A7 返回后 `41/338`，A8 保持 `118/930`。
- 1440×900，body/table `0/0`：A8 源行 O002 仍可见时直接聚焦源行，滚动保持 `0/0`。
- 关闭活动 O002 标签：A7 同样发生滚动变化；A8 保持 `118/930`，焦点落到可见搜索框。
- 390×844：先将 body 设为2400，再点击列表预览入口；浏览器点击会先将预览按钮滚入视口，A_detail 保存的实际列表位置为3809。A7 返回为1006，A8 保持3809，并聚焦可见且有2px焦点环的预览按钮。该用例验证的是保存后的有效位置，不声称复现外部报告中的精确 `2400→1273` 数值。

### P3-a：sticky thead 遮挡

`A_focusBoxVisible()` 检查目标焦点控件是否完全位于列表视口内，并将 `thead.getBoundingClientRect().bottom` 作为内容可见区域上边界。目标被 sticky 表头遮挡时，不再将其视为可聚焦源行，改聚焦可见搜索框。

1440×900 同一测试：
- A7 返回后 `scrollIntoView` 调用计数为1。
- A8 返回后调用计数为0；列表滚动值326保持不变；焦点落在可见 `#a-search`。

### P3-b：焦点环完整

A8 将候选行焦点环改为2px、`outline-offset:-2px` 的内嵌轮廓，并在返回焦点时增加 `.a8-return-focus` 样式，保证鼠标触发的返回路径也有明确焦点反馈。实测 CSS `outlineWidth=2px`、`outlineOffset=-2px`；截图见 `GREEN/focus_ring_1440x900.png`。

### 双列几何与空态

- 有记录：`.a-main` 使用 `align-items:start`，左右列保留共用外框、中央分隔线及各自底边，不恢复强制等高。1440×900 两列底部差178.03px；1024×768 底部差195.16px，均为内容自然高度。
- 零结果：`.a-page:has(.a-empty) .a-main` 切为单列，隐藏右侧旧预览；清除筛选仍可达，点击后恢复24/24，预览不残留陈旧选中项。
- 390×844 响应式列表保持单列，横向无溢出。

## 2. 同脚本 RED/GREEN 汇总

| 场景 | A7 RED | A8 GREEN |
|---|---:|---:|
| P2 body/table 118/930 返回 | FAIL_REPORTED | PASS_REPORTED |
| P2 body/table 0/0 返回 | PASS_REPORTED | PASS_REPORTED |
| P2 关闭活动记录并恢复滚动 | FAIL_REPORTED | PASS_REPORTED |
| P2 390px 非零滚动返回 | FAIL_REPORTED | PASS_REPORTED |
| P3 sticky thead 遮挡回退 | FAIL_REPORTED | PASS_REPORTED |
| P3 2px 焦点环完整 | FAIL_REPORTED | PASS_REPORTED |
| P3 空态单列 | FAIL_REPORTED | PASS_REPORTED |
| 有记录双列自然收口 | PASS_REPORTED | PASS_REPORTED |
| 390px 响应式单列 | PASS_REPORTED | PASS_REPORTED |
| 页面异常 / 横向溢出 | PASS_REPORTED | PASS_REPORTED |

逐项结果、viewport、滚动值、activeElement、thead/row 几何和原始截图均在 `RED/results.json`、`GREEN/results.json` 及同名目录中。

## 3. 几何实测

### 1440×900 有记录

A8 `.a-main` grid columns `833px 365px`，左列 `[216,263.20,833,708.64]`，右列 `[1049,263.20,365,530.61]`；两列各自 `border-bottom:1px`，右列 `border-left:1px`，底部差178.03px。

### 1024×768 有记录

grid columns `594px 310px`，左列高度752.64px，右列高度557.48px，底部差195.16px；没有强制等高。

### 空态

1440×900 / 1024×768 / 390×844 三个视口均隐藏右栏预览，单列展示清除筛选。点击清除后恢复24条记录。

## 4. 冻结件完整性

只读复核原有 `ROI_R01_R12_Round3_Rectified.zip`：
- 根 MANIFEST：66/66，0 mismatch。
- R12 MANIFEST：6/6，0 mismatch。
- R11 MANIFEST：4/4，0 mismatch。
- TRS rc2 MANIFEST：20/20，0 mismatch。

详见 `frozen_verification.txt`。冻结工件未被写入。

## 5. 文件范围证明

HTML 有两个 `<script>` 块。A8 与 A7 的第一个 script（内嵌数据及基础逻辑）逐字节相等；第二个 Design A adapter script 之外的前缀和后缀逐字节相等。唯一差异记录在 `A8_adapter_only.diff`。构建脚本包含上述字节范围断言。

## 6. Product Design 技能调用

本轮实际读取：
- `Product Design / design-qa`：用于实际渲染截图、同视口状态比较、发现优先级与迭代记录要求。
- `Product Design / design-qa/references/qa-rubric.md`：用于检查排版、间距、响应式、状态与键盘焦点。

未运行完整 Product Design Work 工作流、AI-NIE CLI、独立盲评或正式验收。

## 7. 限制

- Playwright 使用 `set_content` 加载实际 HTML 文件内容；本轮未声称 file:// 已验证。
- 38项之外的全路由可访问性、对比度审计、真人操作速度及所有数据语义回归未执行。
- 所有 `PASS_REPORTED` 均为开发者自测，等待用户本机独立复核及 Advisor 盲评。
- A8 不改变候选/演示隔离、只读规则、外部来源、授权边界或 HOLD。

**本轮状态：A8 候选包已生成，等待外部复核；不晋级任何治理状态。**
