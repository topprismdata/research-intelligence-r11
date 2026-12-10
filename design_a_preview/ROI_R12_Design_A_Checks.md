# ROI R12 · 方向 A · 设计副本实测记录

性质：开发者样稿与局部实测，非独立验收。正式实施交接及 Track B 均 HOLD。

## 文件绑定
- 原始 Round3 ZIP：`bd200f80f8ebd2faba55d095d331d51fbb7174f68f84f21f92174a721853b3fe`；包内 66 项 MANIFEST 复算匹配。
- 原始 R12 HTML：`3b2857dea18cb1ff549d92d9c4ce5f046b5f611ea41f1de57198aa5882141ac4`。
- 交付 HTML：`0071e230b1c1d0138267bbc5e52cb04a005e2581345b0cf523208e6407fc6ba3`。
- 从原始 R12 HTML 原字节复制；仅附加 CSS 与三屏展示适配脚本。删除两段附加内容后与原 HTML 字节完全相等。原始脚本、内嵌数据、规则、其他路由及演示未被替换；原文件未改。
- 原始日期、资格、来源、限制来自现有台账。列表限制仅作最多三行视觉摘录，预览与详情保留全文。原日期 Z/偏移按台账字面显示，不推断 IANA 时区或最新状态。

## 实际使用的设计技能与范围
- 通过技能读取工具实际读取 `product-design/index`、`get-context`、`design-qa`（本轮工具回执）。使用已批准的方向A、任务证据优先、视口和状态对照原则，构建本地独立 HTML；视觉比较以同视口旧首页与新首页截图为输入。
- Product Design 插件完整 Work 模式工作流、AI-NIE CLI / 规则编译 / 完整注意力探针：NOT_RUN。没有声称调用了专用前端生成器或取得设计评分。
- 视觉检查发现原初稿长规则段导致行高过大且主 CTA 靠近底部，已压缩摘要、上移入口；窄屏增加当前阻断摘要。已查看修订后的桌面首页、候选、详情、窄屏截图。此为开发侧视觉迭代，不是完整 Product Design QA 门禁。

## 运行环境与入口
- Chromium 144.0.7559.96，Python Playwright，headless，设备像素比1，阻断外部 HTTP 请求。
- 真实文件 URI 尝试：`file:///mnt/data/ROI_R12_Design_A_Prototype.html` → `net::ERR_BLOCKED_BY_ADMINISTRATOR`。INCONCLUSIVE；本地 HTTP 入口也被同一策略阻断（尝试基线）。本 HTML 单文件、内联 CSS/JS/数据，不需要服务端；file:// 实际通过尚未证实。
- 采用 `page.set_content(src.read_text(), wait_until='load')` 将交付文件的真实内容加载进新 Chromium 页面，而非替代图片或 mock DOM；使用 Playwright locator.click/select_option 与键盘执行。测试实际命令 `python /tmp/roi_a_test.py`，随包保留原样脚本 `browser_check.py` 与 stdout `browser_check.log`（脚本中的原运行路径为 /mnt/data）。

## 逐项观察
| ID | 操作 / 预期 | 实际 | 状态 |
|---|---|---|---|
| A01 | 首页加载，Agent 默认收起、首页无地图 | 今日经营；Agent 隐藏，页面无地图 | PASS_REPORTED |
| A02 | 点击 O002 → 候选列表 → 重点筛选 → 选中 O002 | 2/24；保持 O002，预览原记录 | PASS_REPORTED |
| A03 | 点击完整证据 | Huawei ICPC，UTC（Z），Codeforces 原来源；资格/日期/阻断同页 | PASS_REPORTED |
| A04 | 询问当前记录 → 查看资格与阻断 → Esc | ctx O002；UNKNOWN；关闭 Agent | PASS_REPORTED |
| A05 | 返回列表 | 重点筛选保留；焦点 a-row-O002 | PASS_REPORTED |
| A06 | 输入无匹配搜索 → 清除筛选 | 空态出现；恢复 24/24 | PASS_REPORTED |
| A07 | O021 详情 | 原始时区未确认 | PASS_REPORTED |
| A08 | 非零列表滚动 → O007 → 详情 → 返回 | scrollTop 1529 → 1529 | PASS_REPORTED |
| A09 | 市场洞察 → 演示沙盒 → 候选台账 | 原地图可见；DEMO 不使用三屏候选适配；回到今日经营 | PASS_REPORTED |
| A10 | 键盘聚焦/Enter 进入列表、详情、返回 | 三屏可达；返回焦点 O002 | PASS_REPORTED |
| A11 | 390×844 详情截图及宽度 | innerWidth=390，document scrollWidth=390，body scrollWidth/clientWidth=390/390 | PASS_REPORTED |
| A12 | 全部上述执行期间 pageerror | []（仅本次观察范围） | PASS_REPORTED |
| A13 | 直接 file:// | 环境策略阻断 | INCONCLUSIVE |
| A14 | 全量可访问性、Tab 序列、对比度自动审计、834/1024 等完整矩阵、独立审查 | 未运行 | NOT_RUN |
| A15 | AI-NIE 机器门禁与独立盲评 | 未运行 | NOT_RUN |

## 实际截图
| 文件 | 像素 | SHA-256 |
|---|---:|---|
| 00_baseline_1440x900.png | 1440×900 | `0249172976b28962a50f4e855f1370cdd57cf2f781975c96f2ac986659fc3edf` |
| 01_today_1440x900.png | 1440×900 | `f5570674e08c3895a2382fc71320bedeff5a829681174935a0312f6e4211003b` |
| 02_candidates_1440x900.png | 1440×900 | `9629393f910606e8431e092b216b6c88dcdf7c9a067c0a2c7f35d8182f15dd74` |
| 03_evidence_1440x900.png | 1440×900 | `782488d9aacde41ace139cc82c3a768896e3b180a4006c7e90307a3442881e89` |
| 04_mobile_390x844.png | 390×844 | `35ab995538bf8a544413b90ba662ab1f706ecd23255d1d7f6c065bad23febc89` |

局限：窄屏采用单列滚动，非全部字段同时塞进首屏；完整日期/来源可向下滚动。其他原路由保留，不属于本轮视觉验收范围。未验证外部来源真实性，不新增授权、执行或报名能力，不将原历史证据晋级。本轮没有更改原工件或其 MANIFEST。
