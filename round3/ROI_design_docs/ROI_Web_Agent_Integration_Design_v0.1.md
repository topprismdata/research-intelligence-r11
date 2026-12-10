# Research Intelligence · R08 Web Agent 交互与集成设计 v0.1

状态：PROPOSED / PROTOTYPE_CHECKED；不是生产部署或执行授权。2026-12-05。R07 布局为视觉目标，前六轮本体及 TRS rc2 为语义输入；rc2 后续勘误、WP00 实际接口审计和运行门禁仍待完成。

## 1. 成熟件调查与选择

| 候选 | 已确认的上游文档能力 | 适配裁决 / 未决 |
|---|---|---|
| [OMP RPC](https://github.com/can1357/oh-my-pi/blob/main/docs/rpc.md) | JSONL stdio、响应、会话事件、宿主请求、子 Agent 事件 | REUSE FIRST；仅主分支文档，须冻结实际安装版本及 schema；不能假定 19.3.0 与上游一致 |
| [OMP Task](https://github.com/can1357/oh-my-pi/blob/main/docs/tools/task.md)、[Session](https://github.com/can1357/oh-my-pi/blob/main/docs/session.md)、[Session switching](https://github.com/can1357/oh-my-pi/blob/main/docs/session-switching-and-recent-listing.md) | 子 Agent、会话恢复、生命周期 | REUSE；需验证真实会话身份与代次、取消/恢复语义；不可视为安全隔离或任务验收 |
| [AG-UI](https://github.com/ag-ui-protocol/ag-ui) | 运行、文本、工具、状态、活动等事件及人机交互 | ADAPT CANDIDATE；比较直接 HTTP+SSE 与薄映射成本，避免重复 Runtime；不假定 OMP 有官方 AG-UI 适配 |
| [assistant-ui](https://www.assistant-ui.com/docs/concepts/runtime) | React 交互 primitives、自定义后端适配 | REUSE CANDIDATE；只选一个 UI 方案；需许可、可访问性与工具事件渲染验证 |
| [SSE](https://html.spec.whatwg.org/dev/server-sent-events.html) | 服务端单向事件、重连与 Last-Event-ID | CANDIDATE；操作用受控 POST，事件日志重放与去重由服务端实现，重连不自动重发命令 |
| [AG Grid Community](https://github.com/ag-grid/ag-grid/blob/latest/packages/ag-grid-community/README.md) | 表格过滤、排序、分页、定制组件 | REUSE CANDIDATE；高级商业功能不视为免费；先调查必要性 |
| [MapLibre](https://makewithmaplibre.com/data/) | GeoJSON 等地图数据可视化 | REUSE CANDIDATE；正式地图需地域归属规则、底图数据许可及展示规范；原型仅低分辨率 Natural Earth 本地测试数据，无在线地图请求 |
| TRS / DRTM / ANF | 既有科研、决策与学习设计 | 不重复实现治理、科研、知识权威；实际组件和接口通过 WP00 核实 |

来源为本轮公开文档调查，不代表完整许可证审计、版本兼容、安装或实际行为验证。前端原型采用原生 HTML/CSS/JS 以便单文件离线评审；不指定生产框架。

## 2. 逻辑边界

浏览器（业务页面、上下文、会话与提案展示） → 查询/操作 API（认证、访问控制、对象版本、统一指标） → TRS 受控入口 PEP（授权、评价有效性、停止代次、预算、幂等、承诺点） → OMP 适配（实际执行会话、子 Agent、RPC schema） → 原始事件/工件保管 → 业务投影/统一指标 → 浏览器 SSE。

独立评测与证据保管路径不得经研发 Agent 转发为权威结果。Web 端不持有模型凭据、隐藏数据、提交密钥、宿主机任意命令入口。业务数据库不复制 OMP 的所有原始日志；仅保存必要关联及受控证据引用。DRTM 决策提案不是操作授权；ANF 学习资产不修改权限。TRS 后续 P0 勘误（评价代次、撤销、提交恢复、分层预算、阶段失效）在对应门禁前解决，UI 不替代它们。

## 3. 接口契约候选（逻辑而非固定 URL）

| 操作 | 最小输入 | 返回 |
|---|---|---|
| Query | object_type/id/revision、query_id、filter、metric_version、as_of、mode、access_scope | 有来源及缺失状态的只读结果 |
| Create conversation | context binding、profile/config intent、user identity | conversation_id；无执行授权 |
| Send message | conversation_id、context revision、client message ID、message、intent | request receipt、stream ref；接收不是运行成功 |
| Propose action | target IDs、expected revisions、scope、constraints、evidence、max cost、side effects | proposal_id、state、required authorization、expiry |
| Request execution | proposal ID/digest、effective authorization、idempotency key | authoritative receipt；DENY/HOLD/UNKNOWN 可独立出现 |
| Observe / reconnect | authorized run/session IDs、last durable cursor | replay 或 snapshot + cursor；不可重复执行 |
| Cancel / stop | target、scope、authority epoch、reason | accepted/rejected/unknown；在途操作另行对账 |

真实模式不接受 DEMO IDs 或回执。服务端从可信身份确定访问范围，浏览器提交的 scope 只是请求，不是授权。记录切换不自动重定向原会话/提案；同一对象的业务数据版本变化导致写操作必须重新核验。请求幂等键与外部实际提交身份分开。

## 4. 事件映射与可靠性

最小事件包：event_id、sequence/cursor、source_system、source_session_id、source_generation、run_id、assignment_ref、target_ref、data_mode、occurred_at、recorded_at、payload_schema_version、payload_classification、evidence_ref。以执行端实际字段为准，不发明 OMP RPC 命令。

| 运行事件 | 业务投影规则 |
|---|---|
| 消息增量 | 会话流展示；不是科研发现 |
| 工具开始/结束 | 活动；成功不等于工件通过验收 |
| 子 Agent 生命周期 | 实例技术状态；关联 Assignment，不能自动更新为 ACCEPTED |
| 运行 yield / settle / end | 区分临时返回与最终状态，依实际版本协议；不能自动晋级候选 |
| 宿主请求 | 只允许登记的安全工具；权限不足拒绝；UI 点击不是正式审批 |
| 中断/失联 | UNKNOWN / STALE，重新读取实际状态；不得标空闲或自动重发 |
| 独立评价/授权回执 | 仅信任对应独立权威，核验版本、代次、作用域与证据 |

断线恢复：持久事件 cursor、重复事件去重、缺口检测、授权范围内的状态快照；不同 generation 不复用旧执行许可；收到工具执行结果但丢失外部回执时 UNKNOWN/HOLD，按 TRS 规则核对。不承诺仅靠 SSE 就具备 exactly-once 或可靠重放。浏览器关闭或切换标签不取消已获授权的任务。

## 5. 原型实现范围

`Research_Intelligence_R08_Prototype.html` 为独立的离线设计原型。真实模式嵌入 2026-12-04 的候选机会15条、来源35条、指标43条及快照；演示模式嵌入单独的 Execution/Workforce/Decision DEMO。8个一级菜单、可导航工作视图、候选详情六标签、过滤/排序/导出、全局搜索、候选比较、日历窗口、地图图层及候选地点标记、计划偏差、演示容量调整、决策静态例。实际未接入的业务工作视图展示缺失状态；并非全部29个IA条目（28业务视图+1工具入口；P0=19含工具、P1=10）完整实现。地图不将未知国家着色；东京与香港只是种子地点字段候选/会议关联，非已确认举办地。地图底图来自本地 pyogrio 测试数据 Natural Earth lowres（简化、非官方边界声明）。

右侧 Agent 为有限的本地确定性规则演示（不是模型），支持范围内数据问答、调查提案预览。上下文/对话按 mode 和业务对象分离；仅浏览器内存、刷新不保留；不执行、提交、注册、花费或调用外部 Agent。原型未实现真实审批、RBAC、网络事件、跨进程会话恢复、实时采集、后台定时任务、历史竞赛档案或全量知识图谱。

## 6. 生产开发最小顺序（其他 Agent 执行）

1. WP00 / 接入证据：实际 OMP 版本、RPC/SDK/schema、最小会话、子 Agent 事件、恢复与取消、许可证；只在获授权范围内执行。
2. 只读 Vertical Slice：候选台账 → 页面 → 同一对象查询 → 真实 OMP 受控只读会话 → 原始回执/状态展示；无付费或外部副作用除非另有授权。
3. 实际执行投影：关联 Assignment、session/generation、工件、独立验收；丢失事件/重复事件/重启测试。
4. 操作提案及受控执行：在相应 TRS 门禁通过后实施；先合成任务、再真实已授权项目；失败和撤销测试是放行条件。
5. 逐步接入来源、知识、资源及经济账本；只扩大已证明需要的页面，保留真实缺失状态。不得把原型代码直接部署为生产安全入口。

## 7. 原型检查与未验证范围

本轮采用 Chromium/Playwright 对 HTML 内容进行浏览器测试。环境禁止 file:// 导航，改用 set_content 加载完全相同的 HTML 字节；未测试用户机器的本地文件打开行为。22项通过：主页15/35，列表15，重点过滤2，O001/O002上下文与对话隔离，保留筛选与会话，原始时区，地图默认无标记与地点图层2标记，下钻 O011，演示隔离、进度−20pp、容量 DENY/通过仍 UNKNOWN、Agent 读取演示容量、搜索、导航无 JS 错误、窄屏无页面级横向溢出。未完成全面键盘/无障碍检查、所有 IA-T01–21、导出浏览器兼容、真实事件或生产门禁验证；不能据此宣称系统已开发完成。
