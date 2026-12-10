# ROI R12 A7 — Advisor 整改复评

性质：原设计者的开发者自测与视觉自评，非独立盲评；仅供所有者本机及 Advisor 复评。Advisor 已判 A6 未过，旧 9.00 自评分不作为结论。A7 未改变正式交接/Track B HOLD。

## 文件绑定
- A6 原件 SHA-256 `62f412abb1d7c1b3d2b1a1e5f9addb7f40d33503a60e43c11170c602d5edf563`；包内 A6_baseline.html 逐字节相等。
- A7 SHA-256 `b73d2de55ace80114911cd886562cf15f28c1565b45aa342b6966dce7918a101`。
- `check.py` SHA-256 `2e250b2ca82559d7367803dcd58c9c71dcdfd522ae5a271ef917993489d1d0dc`；同一最终脚本分别执行 A6/A7，日志 RED/results.json 与 GREEN/results.json 均绑定源摘要。
- 除 A7 新增的 CSS 及 Design A 展示适配器外，A6 原始 HTML 前缀（包括 R12 内嵌数据、原始规则、原脚本）逐字节相等。A6 原件、R12 冻结件未写入。适配器改动见 A6_to_A7.diff。

## 真实操作 RED/GREEN
Chromium 144.0.7559.96 / Playwright Python；`set_content` 加载实际文件字节文本；拦截 HTTP(S) 外部请求。视口390×844、1024×768、1440×900。未注入业务/应用状态；初始控件由 locator.focus() 放置键盘焦点，再 Enter/Tab/Shift+Tab/Escape，真实 click/select/fill；焦点通过 DOM 几何与 elementFromPoint 中心点命中检测（非完整遮挡面积分析）。没有用“存在 activeElement”代替可见性。初次 21项短验后扩充脚本；扩展联跑曾超时并出现 Playwright EPIPE，随后设置5s默认操作超时，使用同一最终脚本分别重跑；归档最后两个完整运行。

```
python -u check.py A6_baseline.html RED
python -u check.py A7.html GREEN
python -u supplement.py
```

实际执行时 A6 源路径为 `/mnt/data/roi_a4_review/A6.html`，A7 为 `/mnt/data/roi_a7/A7.html`；补验脚本使用 A7.html 同目录。输出目录 RED/GREEN 包含原始 JSON 与截图。

|检查|A6|A7|
|---|---|---|
|390×844 home header Enter|FAIL_REPORTED|PASS_REPORTED|
|390×844 home preview Enter|FAIL_REPORTED|PASS_REPORTED|
|390×844 navigation Enter|FAIL_REPORTED|PASS_REPORTED|
|390×844 explicit return|FAIL_REPORTED|PASS_REPORTED|
|390×844 active tab close|FAIL_REPORTED|PASS_REPORTED|
|390×844 empty clear|PASS_REPORTED|PASS_REPORTED|
|390×844 agent modal focus Escape|FAIL_REPORTED|PASS_REPORTED|
|390×844 Agent close button trigger restoration|FAIL_REPORTED|PASS_REPORTED|
|390×844 Agent Escape trigger restoration|FAIL_REPORTED|PASS_REPORTED|
|390×844 close absent record fallback|FAIL_REPORTED|PASS_REPORTED|
|390×844 geometry and 6 home rows|PASS_REPORTED|PASS_REPORTED|
|390×844 page errors|PASS_REPORTED|PASS_REPORTED|
|1024×768 home header Enter|FAIL_REPORTED|PASS_REPORTED|
|1024×768 home preview Enter|FAIL_REPORTED|PASS_REPORTED|
|1024×768 navigation Enter|FAIL_REPORTED|PASS_REPORTED|
|1024×768 explicit return|PASS_REPORTED|PASS_REPORTED|
|1024×768 active tab close|FAIL_REPORTED|PASS_REPORTED|
|1024×768 empty clear|PASS_REPORTED|PASS_REPORTED|
|1024×768 agent modal focus Escape|FAIL_REPORTED|PASS_REPORTED|
|1024×768 Agent close button trigger restoration|FAIL_REPORTED|PASS_REPORTED|
|1024×768 Agent Escape trigger restoration|FAIL_REPORTED|PASS_REPORTED|
|1024×768 close absent record fallback|FAIL_REPORTED|PASS_REPORTED|
|1024×768 geometry and 6 home rows|PASS_REPORTED|PASS_REPORTED|
|1024×768 page errors|PASS_REPORTED|PASS_REPORTED|
|1440×900 home header Enter|PASS_REPORTED|PASS_REPORTED|
|1440×900 home preview Enter|PASS_REPORTED|PASS_REPORTED|
|1440×900 navigation Enter|FAIL_REPORTED|PASS_REPORTED|
|1440×900 explicit return|PASS_REPORTED|PASS_REPORTED|
|1440×900 active tab close|FAIL_REPORTED|PASS_REPORTED|
|1440×900 empty clear|PASS_REPORTED|PASS_REPORTED|
|1440×900 agent modal focus Escape|FAIL_REPORTED|PASS_REPORTED|
|1440×900 Agent close button trigger restoration|FAIL_REPORTED|PASS_REPORTED|
|1440×900 Agent Escape trigger restoration|FAIL_REPORTED|PASS_REPORTED|
|1440×900 close absent record fallback|FAIL_REPORTED|PASS_REPORTED|
|1440×900 nonzero scroll explicit return|PASS_REPORTED|PASS_REPORTED|
|1440×900 nonzero scroll active close|FAIL_REPORTED|PASS_REPORTED|
|1440×900 geometry and 6 home rows|PASS_REPORTED|PASS_REPORTED|
|1440×900 page errors|PASS_REPORTED|PASS_REPORTED|

合计 A6 14/38 通过、24/38 不通过；A7 38/38 PASS_REPORTED（含每视口页面异常与几何检查），不是38个独立用户任务或生产验收。A6 390 两入口聚焦 O002 y=1113.39，1024 y=876.66，超出视口；A6 关闭活动标签焦点落 BODY。A7 进入列表焦点为标题；显式返回/关闭活动标签复用 A_back，优先恢复选中行，必要时滚入可见区域或回退标题。1440 非零表格滚动：A6 显式返回1276→1276、关闭1276→0；A7 两者均1276→1276。390 返回若原记录在视口外，恢复焦点优先于严格像素滚动保持。缺失记录测试：过滤至0条，再通过已开记录标签进入，关闭后焦点回到可见标题，无陈旧预览。

Agent 在 A 三屏使用覆盖式 dialog，打开时主区与导航 inert，Tab/Shift+Tab 循环、Escape 和关闭按钮返回触发入口。其他原路由的 Agent 原行为未扩展为全站 modal；完整全路由可访问性 NOT_RUN。活动标签保留原全名 aria-label/title、视觉 ellipsis，不再截断原文。源状态与日期/资格/授权未改。

## 排版整改及证据
- 下一步列增加宽度（25%→28%），word-break normal / overflow-wrap break-word / line-break strict / pretty；未减小字号。超长条目仍通过三行省略+title和详情原文可达，不伪造摘要。右栏长句保留完整字串，单字孤行改善为词组换行，仍有短尾行。
- 详情阻断提示将“下一步核验建议（不是分派）”从悬空尾注移至阻断文本前，同一框内连续阅读；原资格/来源/时间/HOLD 保留。
- 低结果与空态左右独立高度，去掉填满左栏的空白白色块；无结果时右栏显示未选中，清除筛选可达。
- GREEN/today_1440x900.png 六条完整队列，最后一行底部 y=812.56；GREEN/detail_390x844.png 可同时看到原始阻断、资格、日期、来源。此处保留全量详情通过滚动访问，不将其他字段删除。
- GREEN/supplement.json：实际查24条、O002 URL/UTC Z/UNKNOWN、Agent 本地查询、候选/DEMO 切换。仅此局部范围，不宣称全量回归。

## 固定五项视觉自评（仅从截图，不把测试成功计入评分）
评分尺度：8=可用但有明显缺点；9=内部专业评审可展示，只剩轻微打磨；10=本范围无实质扣分。A6 的旧自评9.00不作为本轮结论。对照图均为左A6、右A7，同记录/视口/操作阶段；焦点图的焦点状态有意不同（相同关闭标签操作的真实结果）。比较图拼接不改变原PNG，单图原始像素1440×900或390×844。

|维度|A7 分|截图与具体扣分|
|---|---:|---|
|首屏任务焦点与信息层级|9.1|GREEN/today_1440x900.png：六条完整、HOLD在队列上方，右侧是同一记录证据。-0.9：首页底部辅助说明接近视口边缘，摘要与顶部标题间仍略紧。|
|中英文排版、表格扫读与对齐|8.8|GREEN/all_1440x900.png、GREEN/today_1440x900.png：日期与列稳定，长核验文字不再强制拆词，O020/O021保留省略且详情可查。-1.2：部分长名/来源仍为双行，右栏O002阻断有两字尾行，元数据密度不完全均衡。未到只剩轻微排版打磨的9。|
|证据与阻断阅读顺序、真实性边界及空态|9.2|GREEN/detail_1440x900.png、GREEN/empty_1440x900.png：完整原始日期、来源、UNKNOWN和HOLD；空态无旧记录。-0.8：桌面日期在节点与主字段重复，边界说明文字略密。|
|视觉一致性与完成度|8.9|compare_list_1440x900.png、compare_empty_1440x900.png、GREEN/detail_1440x900.png：分隔线与表面一致、两列不再强制等高。-1.1：低结果时右栏仍明显高于左栏，虽是合理内容高度，但视觉收口不完全平衡；顶部应用壳仍偏通用后台。|
|窄屏可读性与焦点反馈|9.1|GREEN/detail_390x844.png、GREEN/focus_1440x900.png：阻断/资格/来源在同一首屏；返回焦点轮廓清楚。-0.9：390顶部三层导航、标签及返回入口仍占用一定高度，细长证据链接需要持续阅读。|

等权原始分：(9.1+8.8+9.2+8.9+9.1)/5 = 9.02。单项最小8.8。本轮开发者自评数值过线，但保留排版与视觉一致性不足9的扣分；不得等同Advisor盲评通过或正式验收。没有真人扫读速度实验，未对其量化。

## 限制及技能
实际调用 Product Design `design-qa` 技能读取工具；按实际截图捕获、同尺寸并排比较与优先缺陷修复执行本地 CSS/JS 及 Chromium 检查。完整 Product Design Work 工作流与 AI-NIE CLI/盲评 NOT_RUN。全量对比度、全路由无障碍、全量治理/数据校验 NOT_RUN。file:// 本轮尝试返回 `Page.goto: net::ERR_BLOCKED_BY_ADMINISTRATOR at file:///mnt/data/roi_a7/A7.html`，INCONCLUSIVE，所有者本机补验（见 GREEN/supplement.json）。

复评包仅供所有者/Advisor复核，非最终交付；独立盲评及治理晋级未作出。
