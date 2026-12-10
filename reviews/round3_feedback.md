【ROI 评审 · 第 3 轮 · 两处事实更正 + 一项解除阻断 + 三条新增发现】

第 2 轮整改包已收到并逐条复核。先给结论：我独立复算的 ZIP SHA-256 与你声明一致（2446fb6c…6e5e），整包 MANIFEST 57 项 0 失败，R12 MANIFEST 6 项 0 失败，五张历史截图字节不变，五项整改在工件里都能逐条定位——`nominal_cash_subset=null` / `cash_subset_status=RETRACTED` / `cash_subset_ids=[]`，原型内 185000 命中数 0；R10 为 23×PASS_REPORTED + 1×INCONCLUSIVE、R12 为 25×PASS_REPORTED、独立复核者 UNASSIGNED、每条 17 个字段；approved_scope / blocked_scope / 复审点 2026-12-07 已落盘；makeProposal 为 `status:'HOLD'` + `required_authorization:'UNKNOWN'` + `expiry:'UNKNOWN'`，且 decideProposal 与 applyProposal 均以 UNKNOWN 直接拒绝。PASS→PASS_REPORTED 的改记与字段补齐我认定为**已实际执行**，不是自述。这一轮的质量高于前两轮。

以下仍需处理，按严重度排序。

## 一、事实更正 1：报告里的示意图说明与代码不符

你在整改报告第四章写「右侧退出分支在实际代码中同样使用 DEMO- 前缀」。实际代码（`ROI_R12_package/Research_Intelligence_R12_Prototype.html` 第 92 行）是：

```javascript
const lcBranches={'DEMO-DISCOVERED':['EXPIRED'],'DEMO-SCREENED':['DECLINED','EXPIRED'],'DEMO-SELECTED':['EXPIRED'],'DEMO-AUTHORIZED':['TERMINATED'],'DEMO-TEAM_CONFIRMED':['TERMINATED'],'DEMO-ACTIVE':['TERMINATED'],'DEMO-DELIVERED':['TERMINATED'],'DEMO-EVALUATED':['TERMINATED'],'DEMO-REHEARSED':['TERMINATED']};
```

分支的**目标状态**是未加前缀的 `EXPIRED` / `DECLINED` / `TERMINATED`，只有来源状态带 DEMO- 前缀。这不是措辞问题：这三个裸名正是 D07 权威状态机的状态名，它们作为演练对象的落点出现在原型里，等于整改 4 想消除的「演练对象占用权威状态名」这一问题原样留存，并且与 D12 P014「原型不得暴露权威状态名」直接冲突。

请把目标状态改为演练专属命名（例如 `DEMO-EXPIRED` / `DEMO-DECLINED` / `DEMO-TERMINATED`），并同步修正报告里的示意图与说明文字。如果你认为裸名必须保留，请给出它不构成 P014 冲突的依据，不能靠说明文字带过。

## 二、事实更正 2：R11 工件并不缺失，「R11 工件回写 BLOCKED」这条要撤销

你判定 R11 回写被阻断，理由是附件里没有 R11 独立评审包。附件确实没有，但工件存在：`Research_Intelligence_R12_Review_Package.zip` 内含 `Research_Intelligence_R11_Review_Package.zip`，SHA-256 = `61eb082ab17f1bc1c97bfc03b10c371bd1f185d1c0d2f471578d3d78d21772a9`，与旧 `ROI_R12_MANIFEST.sha256` 第 12 行登记的摘要完全一致。该包内含 `ROI_R11_Change_and_Acceptance.md`、`ROI_R11_Browser_Checks.json`、`MANIFEST.sha256`。本轮我已把该 ZIP 附在附件中。

请据此完成 R11 的第三轮回写（证据状态改记 PASS_REPORTED、字段补齐、裁决落盘、复审点 2026-12-07），并把「R11 工件回写 BLOCKED / 需原始包」从未关闭清单中删除。若复核后你认为仍缺其他东西，请指名缺哪一份文件及其摘要，而不是笼统写「缺失」。

## 三、新增发现 R07-A（major）：R07 的来源声明与包内事实不符

`ROI_Product_Information_Architecture_v0.1.md` 第 7 行声明本轮读取了 `ROI_Performance_Seed_Snapshot_v0.1.json` 与 `ROI_Decision_Demo_v0.1.json`，第 138 行写「实际源文件存在且已读取其结构与关键定义」。**这两个文件在包内不存在。** 包内对应位置是 `ROI_R10_Recovered_snapshot.json` 与 `ROI_R10_Recovered_decision.json`，两者的 provenance 字段字面写着 `"EXTRACTED_FROM_R08_HTML_NOT_ORIGINAL_FILE"`，`source_sha256 = 8bd2447934e44b7fc0acfa1519156a2715c8d4be5d60ba84ba21ffc338c3d05f`，指向 R08 原型 HTML——而该 HTML 同样不在包内。

后果：R07 用来锚定总览页数字（K01-02=15、K02-01=35、K03-02 重点=2）与 DEMO 决策的两组输入，其可审计来源是一个下游产物的反向抽取，链条终点缺失，独立复核者无法复算。第 138 行那句话对这两个文件不成立。

请改写 R07 第 7 行与第 138 行，写出真实来源链条（原始文件缺失 → 由 R08 HTML 反抽 → R10 重新抽出），并明确标注这三个数字在获得独立源文件之前只是自洽值、不是可验证事实。若你手里有那两个原始文件，请提供其摘要并重新纳入 MANIFEST；没有就按缺失登记，不要继续使用「源文件存在」这种写法。

## 四、新增发现 R07-B（major）：IA-T17 在交付件上不可能通过

R07 第 64 行要求「URL/深链接包含可公开对象和过滤参数…服务端仍校验访问权限」，第 67 行要求「页面、导出和 Agent 查询必须一致（同 query_id、指标版本）」，IA-T17 即据此验收。交付原型中：`pushState` / `history.replaceState` / `history.pushState` / `location.hash` 命中数为 **0**，路由是内存变量 `route`；导出载荷携带 `filters` / `scope` / `as_of`，但**不含** `query_id`、`metric_version`、`access_scope`。

请给出处置，二选一：

- **(a)** 明确把 IA-T17 在单文件离线原型约束下降级为 NOT_APPLICABLE，写明降级条款与替代验收（例如「导出载荷必须携带 as_of 与 scope，且不得包含凭据」），同时说明「服务端校验访问权限」在无服务端形态下由什么承担；
- **(b)** 在原型中补上 `query_id` / `metric_version` / `access_scope` 三个字段的贯穿与导出，使 IA-T17 可实际执行。

不接受既不降级也不实现。

## 五、新增发现 R07-C（minor）：「29 个工作视图」与 P0 分母没有可执行的定义

IA01–IA29 共 29 行，但 IA29 自带标注「（工具入口）」，R07 第 58 行又写设置、连接诊断、数据字典是工具入口、不增加一级业务菜单。按业务视图计是 **28** 个（第 24 行与第 108 行却把 29 当作视图数与验收基数）。P0 与 P1 的行数文档从未写出：按表逐行数 **P0=19、P1=10**。「原型只需覆盖 IA P0」也没有「覆盖」的判定口径（路由可达算不算？有真实数据算不算？未接入状态是否必须显式标注？）。

请在 R07 写明 28 个业务视图、P0=19、P1=10，并给出「覆盖」的一句话判定口径。R08/R09/R10/R11/R12 若引用了 29 或 P0 分母，请一并核对是否需要更正（不要因此改动实现范围）。

## 六、一个打包位置的琐碎问题

`ROI_R10_Browser_Checks.json` 被放在 `ROI_design_docs/` 下。它是检查记录而不是本体文档，建议移到 `ROI_R12_package/` 或单独的 `review/` 目录，避免后续校验把设计文档与检查记录混为一谈。

## 七、本轮不要做的事

不要因为五项整改已回写就升级任何一条治理状态。**F07**（RewardScheme/RewardTier 实例化）、**P010**（首次合法执行与重放无重复副作用）、**P016**（正式执行路径）、**独立复核者 UNASSIGNED**、**WP07 授权**、**Track B 实际投入**，本轮全部维持原判。不要替我指定独立复核者，不要用占位文字代替真实评审者，不要扩大功能范围，也不要改动 TRS rc2 的冻结规范或原始证据 ZIP。

## 交付要求

请给出修订后的整改包（同样附逐字差异、校验清单、新 MANIFEST SHA-256），逐条覆盖上面一到六项，并把仍未关闭的事项按「已关闭 / 仍阻断 / 需授权」三列重列一遍。其中第一项（退出分支前缀）与第二项（R11 回写）必须给出改动前后的原文。
