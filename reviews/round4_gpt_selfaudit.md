# ROI 第 4 轮 · GPT 开发者自审（非独立证据）

会话：https://chatgpt.com/c/6b136811-3678-83e9-8470-65ddf28bdb54

我会把历史记录的忠实转录、历史行为是否可证、当前字节是否符合整改三件事分开核对。只在临时目录运行检查，不改动第三轮工件；J3–J7 等治理及独立性裁决留给指定人员。

已找到第三轮当时实际执行的临时测试脚本。它使用 JavaScript 直接设置源状态，再调用 DOM 的 `.click()`，不是从初始状态逐级操作的完整用户路径。这次我已按固定分支清单重新执行 R11、R12 共 20 条分支，用 Playwright 点击按钮，并逐条保存点击前后状态、事件、终态拒绝结果和原始日志摘要；20 条均通过，但仅是开发者自测。

J1 的第一遍逐条对账已完成：70 条 `actual` 全部忠实转录原检查记录，70 条登记的原检查文件摘要也全部匹配。与第三轮当前工件对照，得到 49 条限定范围 MATCH、5 条 MISMATCH、16 条 UNVERIFIABLE；5 条不符均涉及已主动撤销的旧奖金或模拟批准路径，不能据此改写历史 PASS_REPORTED。现在继续核对两份差异文件与实际字节变更，包括未列入 diff 的文件。

# ROI R01–R12 · 第 4 轮开发者自审

**审查范围：J1、J2、J8。证据提供者：原工件开发者。性质：开发者自述，不是独立验收。**

本轮没有修改第 3 轮工件、TRS rc2、原始证据包及历史检查记录，也没有重新裁决授权、正式实施交接、Track B 或任何独立性问题。

本轮自审发现了此前整改报告未充分披露的问题。因此，我不能维持“整改全部无误”的表述。

## 00｜自审结果总览

| 审查项 | 实际结果 | 开发者证据状态 |
|---|---|---|
| J1 历史 actual 转录忠实性 | 70/70 与原记录一致 | PASS_REPORTED |
| J1 当前工件逐条对账 | 49 MATCH、5 MISMATCH、16 UNVERIFIABLE | INCONCLUSIVE |
| J2 整改内容对账 | 57 项：53 YES、4 PARTIAL | INCONCLUSIVE |
| J2 原始 diff 严格重放 | 94 个差异块，93 个精确匹配，1 个格式缺陷 | FAIL_REPORTED |
| J2 未申报实质性文件修改 | 在本次可获得基线及文件比较范围内未发现 | PASS_REPORTED |
| J8 第 3 轮原证据形态 | 缺少必要的逐项证据绑定 | FAIL_REPORTED |
| J8 本轮重新执行退出分支 | R11、R12 各 10 条，共 20 条通过 | PASS_REPORTED |

其中 MATCH、MISMATCH、UNVERIFIABLE 和 YES、NO、PARTIAL 仅为本轮指定的**对账结果分类**，不作为 D12 证据状态或新增正式门禁词表使用。

### 本轮必须披露的四项问题

| ID | 发现 |
|---|---|
| DEV-01 | R12 的 25 条历史检查 `raw_artifact` 路径指向整改后的 JSON，而登记摘要属于原始 JSON，第三方仅凭第 3 轮包不能正确解析该证据引用。 |
| DEV-02 | R10 验收报告仍保留旧模拟批准、应用计划及回执路径的描述，虽有全局历史限定，但局部措辞没有充分说明该路径已被主动撤回。 |
| DEV-03 | 第二轮 diff 第 1847 行存在 `-}+` 拼接，导致一个差异块不能按原始 diff 严格重放。 |
| DEV-04 | 第 3 轮退出分支检查只保存汇总结果；执行脚本使用直接状态注入与 DOM `.click()`，没有保存逐分支原始观察，也不是从初始页面完整操作的用户路径。 |

这四项全部保留，不自行修改工件。

---

# J1｜70 条 actual 逐条对账

## J1.1 审查方法与判定口径

此次对账分成两个相互独立的层次：

1. **历史记录忠实性：** 当前 `actual` 是否逐字段等于原始检查 JSON 的对应记录。
2. **当前工件符合性：** 历史 `actual` 所描述的功能、数字或行为，是否仍存在于第 3 轮工件。

第一层全部匹配，不意味着第二层全部匹配，更不意味着历史执行本身已经得到验证。

<card gap={3}>
  <grid columns={3}>
    <grid-item>
      <caption>当前限定范围 MATCH</caption>
      <title size="2xl" color="success" tabularNums={true}>49</title>
    </grid-item>
    <grid-item>
      <caption>MISMATCH</caption>
      <title size="2xl" color="danger" tabularNums={true}>5</title>
    </grid-item>
    <grid-item>
      <caption>UNVERIFIABLE</caption>
      <title size="2xl" color="warning" tabularNums={true}>16</title>
    </grid-item>
  </grid>
  <box direction="row" height={14} radius="full" clip={true} gap={0}>
    <box background="#46916a" width="70%"/>
    <box background="#c65c5c" width="7.142857%"/>
    <box background="#ba914c" width="22.857143%"/>
  </box>
  <caption>分母为 70 条历史检查记录。MATCH 只代表本轮限定对账范围内一致，不是正式通过率。</caption>
</card>

### 原始记录定位

| 轮次 | 当前检查记录 | 原始检查记录来源 |
|---|---|---|
| R10 | `review/ROI_R10_Browser_Checks.json` | 原始 R11 ZIP → `baseline/Research_Intelligence_R10_Review_Package.zip` → `ROI_R10_Browser_Checks.json` |
| R11 | `ROI_R11_package/ROI_R11_Browser_Checks.json` | 原始 R11 ZIP → `ROI_R11_Browser_Checks.json` |
| R12 | `ROI_R12_package/ROI_R12_Browser_Checks.json` | 第一轮原始证据 ZIP → `ROI_R12_package/ROI_R12_Browser_Checks.json` |

三份当前记录共 70 个 `actual`，全部与原始对应 JSON 对象相等，70 个 `raw_artifact_sha256` 值也全部与对应原始检查文件的实际摘要一致。

**但摘要正确不等于证据路径正确。** R12 的路径引用缺陷另在 J2 登记。

## J1.2 完整 70 条逐项对账表

完整表格已按你指定的五列 TSV 格式生成，没有抽样、省略或合并检查项。每一条均附实际执行命令、原始 JSON 路径、当前 JSON 路径及本轮探针观察记录定位。

**[阅读完整 Markdown 自审报告（含全部70条 J1、57条 J2、94个 diff 差异块及20条 J8 补测记录）](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit.md)**

原始机器可读表：

- [J1.tsv — 全部70条逐项对账](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J1.tsv)
- [J1_transcription.json — 全部70条原始 actual 及摘要比较](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J1_transcription.json)
- [J1_observations.json — 逐项实际执行表达式与观察结果](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J1_observations.json)
- [j1_audit.py — 本轮实际执行脚本](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/j1_audit.py)

实际执行命令：

```bash
python j1_audit.py /tmp/roi4 .
```

完整 Markdown 文件内嵌了所有表格原文，而不是仅引用统计结果。下面在正文中集中披露全部不一致及不可验证项，便于独立复核者确定优先检查范围。

### J1.3 全部 5 条 MISMATCH

| test_id | 历史 actual | 第3轮实际情况 |
|---|---|---|
| ROI-R10-LOCAL-11 | demo plan receipt | 当前提案 HOLD，receipt 为 null |
| ROI-R10-LOCAL-20 | click-driven simulated approval and receipt | 原模拟批准及应用路径已被阻断 |
| ROI-R12-LOCAL-07 | 现金池唯一方案及原币合计 | 聚合已撤销，不再成立 |
| ROI-R12-LOCAL-15 | 地域现金图层仅2条 | 当前现金层没有可绘制记录，界面明确标注撤销，而非金额为零 |
| ROI-R12-LOCAL-16 | 现金组成下钻恰好四项 | 原四项聚合下钻已撤销 |

上述五条都与已明确要求实施的整改有关，不是未经申报的功能退化。

**不应将当前工件改回旧行为，也不应篡改原始 actual。** 应当明确区分历史测试对象与当前版本，其中 R10 报告的历史路径标注仍有改善必要。

### J1.4 全部 16 条 UNVERIFIABLE

| test_id | 不可验证原因 |
|---|---|
| ROI-R10-LOCAL-06 | 原地图下钻具体目标及期望集合未留存 |
| ROI-R10-LOCAL-09 | 原首页容量同步完整操作序列、输入及断言未留存 |
| ROI-R10-LOCAL-10 | 原方案比较容量同步断言未留存 |
| ROI-R10-LOCAL-12 | 当前 UNKNOWN 授权阻断先于旧版本失效检查，不能证明原 STALE 路径实际执行 |
| ROI-R10-LOCAL-16 | 原真实模式隔离检查边界未定义 |
| ROI-R10-LOCAL-18 | 历史无页面错误记录缺少对应观察范围及原日志 |
| ROI-R10-LOCAL-19 | 原 file:// 加载失败记录忠实保留；本轮未重新执行原加载环境 |
| ROI-R10-LOCAL-22 | 原真实模式冒烟路由集合未留存 |
| ROI-R10-LOCAL-23 | 原演示模式冒烟路由集合未留存 |
| ROI-R10-LOCAL-24 | 历史按钮检查无页面错误缺少完整日志与操作序列 |
| ROI-R11-LOCAL-17 | 原 R10 容量同步回归具体断言未留存 |
| ROI-R11-LOCAL-21 | 历史无页面错误缺少完整观察范围 |
| ROI-R12-LOCAL-19 | 当前检查了 O016 的节点与证据，但原“完整节点”范围未定义 |
| ROI-R12-LOCAL-21 | 当前确认候选计数24，不能还原原 Agent 数据缺口查询完整断言 |
| ROI-R12-LOCAL-24 | 原13个工作视图的具体路由集合未留存 |
| ROI-R12-LOCAL-25 | 原观察范围与运行日志不足，无法重建历史异常检查 |

这16条不是已发现功能失败，而是**现有证据不能支持完整对账**。不能为了减少 UNVERIFIABLE 数量，把本轮局部测试冒充历史完整检查。

## J1.5 历史检查实际由谁、在什么入口、用什么命令执行？

能够追溯的仅限原报告保存的以下信息。

| 轮次 | 能够追溯的执行环境与入口 | 证据位置 |
|---|---|---|
| R10 | Playwright / Chromium，1536×1024，set_content；包含实际按钮路径及 JS 状态探针 | 原 R10 `ROI_R10_Change_and_Acceptance.md` L25–28 |
| R11 | Chromium / Playwright set_content，1536×1024；UI 按钮、状态探针及少量回归 | 原 R11 `ROI_R11_Change_and_Acceptance.md` L23–26 |
| R12 | Chromium set_content；10项静态检查及15项浏览器检查 | 原 R12 `ROI_R12_Change_and_Acceptance.md` L26–27 |

R10 原报告保存的按钮路径是：

```text
演示沙盒
→ 方案比较
→ 生成模拟改期提案
→ 模拟批准
→ 模拟应用计划
```

R10 第19条还保存了原始失败文字：

```text
Page.goto: net::ERR_BLOCKED_BY_ADMINISTRATOR
at file:///mnt/data/Research_Intelligence_R10_Prototype.html
```

除此之外，三轮原始70条检查的以下信息，在当前可获得证据范围内均为**未留存、不可追溯**：

| 字段 | 追溯结果 |
|---|---|
| 实际执行者身份 | UNKNOWN |
| 原始完整测试脚本 | 未找到 |
| 原始精确 Shell 命令 | 未留存、不可追溯 |
| 逐项实际进程退出码 | UNKNOWN |
| 逐项执行时间 | UNKNOWN |
| TRS WP 绑定 | UNKNOWN |
| 原始浏览器完整运行日志 | 未留存、不可追溯 |
| 独立复核者 | UNASSIGNED |

本轮确实找到了第三轮整改时使用的临时脚本，但它不是 R10、R11、R12 原始70条检查的执行脚本。两者不得混淆。

## J1.6 PASS_REPORTED 与 current_revision_status=NOT_RUN 如何同时成立？

两个字段描述的是不同对象和不同时间的证据。

<box border radius="lg" padding={3} gap={2}>
  <row align=start>
    <box flex={1}>
      **原历史版本**

      <caption>历史检查申报记录</caption>
    </box>
    <text color="secondary" weight="medium">PASS_REPORTED</text>
  </row>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
  </row>
  <box background="surface-secondary" radius="md" padding={2}>
    <text textAlign="center" size="sm">工件发生修改，原测试证据不自动继承</text>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
  </row>
  <row align=start>
    <box flex={1}>
      **第3轮修订版本**

      <caption>原70条检查对当前版本的有效状态</caption>
    </box>
    **NOT_RUN**
  </row>
</box>

- 历史版本：69项 PASS_REPORTED，1项 INCONCLUSIVE。
- 当前修订版本：原70条检查的 `current_revision_status` 均为 NOT_RUN。
- 本轮新执行的局部探针：另行保存为本轮开发者自测证据，不覆盖历史记录，也不自动改变原70项状态。

**如果询问第3轮工件是否已通过原70项检查，正确答案是 NOT_RUN。**

## J1.7 超出实际观察范围的断言

这里需要特别谨慎：因为历史完整日志未留存，我不能确证当时观察范围究竟有多大。因此，下表是逐项发现的**措辞超范围风险及证据边界问题**，不是认定历史测试造假。

| test_id（省略 ROI- 前缀） | 原断言或风险 | 可支持的限定解释 |
|---|---|---|
| R10-LOCAL-18 | no page errors | 所执行探针期间未观察到错误 |
| R10-LOCAL-24 | no UI page errors | 所执行按钮路径未观察到错误 |
| R11-LOCAL-21 | no page error | 已执行检查期间未观察到错误 |
| R12-LOCAL-05 | 无伪造项目/成本 | 被检查字段为空或未接入，不证明全部数据真实性 |
| R12-LOCAL-08 | 所有新增都有证据和节点 | 对应对象存在，不代表来源事实已核验 |
| R12-LOCAL-10 | 独立JSON与内嵌数据一致 | 单独文件一致，不代表独立来源或独立评审 |
| R11-LOCAL-11 | two independent candidates | 两个合成对象状态隔离，不代表科研或评审独立性 |
| R12-LOCAL-19 | 详情显示完整节点及证据 | 缺少“完整”的正式分母 |
| R12-LOCAL-07 | 现金池唯一方案及原币合计 | 原记录算术与ID检查，不证明合法奖励方案 |
| R12-LOCAL-15 | 地域现金图层仅2条 | 原图层显示数量，不证明奖金地域归属事实 |
| R12-LOCAL-16 | 现金组成下钻恰好四项 | 原界面对象数量，不证明有效现金池 |
| R10-LOCAL-06 | map drill exact | 原目标集合未留存，不能外推全部地图 |
| R10-LOCAL-09 | capacity overview sync | 不能外推所有约束及组合 |
| R10-LOCAL-10 | capacity comparison sync | 不能外推所有容量计算 |
| R10-LOCAL-16 | real mode isolation | 界面及内存状态隔离，不是安全隔离 |
| R11-LOCAL-17 | R10 capacity sync regression | 少量回归，不是 R10 全功能回归 |
| R12-LOCAL-21 | Agent数据缺口跟随新计数 | 本地预设查询结果，不证明真实 Agent 一致性 |
| R10-LOCAL-22 | real route render smoke | 路由渲染冒烟，不是功能覆盖 |
| R10-LOCAL-23 | demo route render smoke | 演示路由冒烟，不是功能覆盖 |
| R12-LOCAL-24 | 13个工作视图渲染冒烟 | 不能换算成13个功能视图完成 |
| R12-LOCAL-03 | 演示数据原样保留 | 数据保留，不代表所有历史行为保留 |
| R11-LOCAL-12～16 | 模拟拒绝、负向结项、模拟操作隔离 | 仅限本地合成情景，不代表真实业务事务 |

R12-LOCAL-25 的原文是“浏览器未观察运行异常”，其措辞本身正确；问题是历史观察范围和原始日志不足，不应将这一条误判为措辞失实。

上述每项的原文、当前观察和实际命令均保留在 J1 完整证据表中。

---

# J2｜第2/3轮整改逐条对账

## J2.1 完整对账结果

<grid columns={3}>
  <grid-item>
    <card gap={1}>
      <caption>整改效果存在</caption>
      <title size="2xl" color="success" tabularNums={true}>53</title>
      <caption>YES</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>部分存在或证据不足</caption>
      <title size="2xl" color="warning" tabularNums={true}>4</title>
      <caption>PARTIAL</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>完全不存在</caption>
      <title size="2xl" tabularNums={true}>0</title>
      <caption>NO</caption>
    </card>
  </grid-item>
</grid>

实际核对分为两层：

- **57项整改语义对账**：检查报告申报的效果是否仍存在于第3轮工件。
- **94个原始 diff 差异块对账**：检查所有记录的字节修改是否实际发生、是否被后续修改替代，并尝试精确重放。

完整交付：

[**J2.tsv — 全部57项整改对账表**](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J2.tsv)

[J2_hunks.tsv — 全部94个差异块对账表](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J2_hunks.tsv)

[J2_hunk_replay.json — 逐块重放和字节比较结果](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J2_hunk_replay.json)

[J2_inventory.json — 各轮完整文件增删改账本](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J2_inventory.json)

[j2_audit.py — 实际执行脚本](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/j2_audit.py)

实际命令：

```bash
python j2_audit.py /tmp/roi4 .
```

## J2.2 全部整改覆盖索引

以下为57项机器可读对账表的业务分组索引。完整 TSV 中各项均独立成行，包含报告短引用、具体路径、行号或 JSON 定位以及整改结果。

| change_id | 对账内容 | 当前字节结果 |
|---|---|---|
| R2-01 | Snapshot 头条撤销 | YES |
| R2-02 | Market Evidence 派生现金池标记撤销 | YES |
| R2-03 | Opportunity Registry 单条奖励事实保留 | YES |
| R2-04 | 原型驾驶舱、地图、趋势撤销 | YES |
| R2-05 | R12验收报告奖金撤销 | YES |
| R2-C10 | R10检查状态及17字段 | YES |
| R2-V10 | R10项目裁决回写 | YES |
| R3-C11 | R11检查状态及17字段 | YES |
| R3-V11 | R11项目裁决回写 | YES |
| R2-C12 | R12检查状态及17字段 | PARTIAL |
| R2-V12 | R12项目裁决回写 | YES |
| R3-L11a | R11分支、按钮、事件命名统一 | YES |
| R3-L11b | R11退出终态不可推进 | YES |
| R3-L11c | R11 D07/D08限定提示 | YES |
| R3-L12a | R12分支、按钮、事件命名统一 | YES |
| R3-L12b | R12退出终态不可推进 | YES |
| R3-L12c | R12 D07/D08限定提示 | YES |
| R2-P10a | R10提案 HOLD及两个字段 | YES |
| R2-P10b | R10批准、应用阻断 | YES |
| R2-P10c | R10契约缺口提示 | YES |
| R3-P11a | R11提案 HOLD及两个字段 | YES |
| R3-P11b | R11批准、应用阻断 | YES |
| R3-P11c | R11契约缺口提示 | YES |
| R2-P12a | R12提案 HOLD及两个字段 | YES |
| R2-P12b | R12批准、应用阻断 | YES |
| R2-P12c | R12契约缺口提示 | YES |
| R2-04R | 生命周期示意图纠正 | YES |
| R3-02A | R11原始包保存 | YES |
| R3-02B | R11内嵌知识及机会数据保留 | YES |
| R3-A1 | R07原始文件存在声明撤销 | YES |
| R3-A2 | R07三个数的事实边界 | YES |
| R3-A3 | R07来源链原文纠正 | YES |
| R3-B | IA-T17离线降级条款写入 | YES |
| R3-C1 | R07视图28/1及P0/P1分母 | YES |
| R3-C2 | R08引用口径纠正 | YES |
| R3-C3 | R09引用口径纠正 | YES |
| R3-C10 | R10验收附记分母 | YES |
| R3-C11 | R11验收附记分母 | YES |
| R3-C12 | R12验收附记分母 | YES |
| R3-06 | R10检查记录归位 | YES |
| R3-T | TRS冻结规范字节不变 | YES |
| R2-S1 | 历史日历截图字节不变 | YES |
| R2-S2 | 历史动态截图字节不变 | YES |
| R2-S3 | 历史地图截图字节不变 | YES |
| R2-S4 | 历史机会截图字节不变 | YES |
| R2-S5 | 历史总览截图字节不变 | YES |
| R3-S6 | 原R11/R10截图作为历史证据 | YES |
| R2-REPORT10 | 历史模拟批准及回执的表述 | PARTIAL |
| R2-DIFF47 | 完整逐字差异可重放 | PARTIAL |
| R3-LOG | 第3轮逐分支测试证据 | PARTIAL |
| R2-Q5 | FAIL_REPORTED对等更正 | YES |
| R2-Q4 | 4项未映射、2项部分映射更正 | YES |
| R3-02C | 原件缺失阻断删除的文字回写 | YES |
| R3-M1 | 整包MANIFEST | YES |
| R3-M2 | R11 MANIFEST | YES |
| R3-M3 | R12 MANIFEST | YES |
| R3-M4 | TRS MANIFEST | YES |

其中 R3-B 的 YES 仅代表降级条款已经写入文件；不代表我认定其治理依据成立。R3-02C 同样只核对报告文字，不裁决 J4 的关闭项状态。

## J2.3 四条 PARTIAL 的具体问题

### DEV-01｜R12 原始证据引用不正确

文件：

`ROI_R12_package/ROI_R12_Browser_Checks.json`

定位：

```text
/checks/0..24/raw_artifact
/checks/0..24/raw_artifact_sha256
```

全部25条检查的 `actual` 均正确转录，原始摘要也正确，但 `raw_artifact` 指向当前被改写的检查 JSON，而不是原始证据 ZIP 中的 JSON。

因此存在：

```text
登记路径所指向的文件字节
≠
登记 SHA-256 所对应的文件字节
```

这是实际的**证据引用缺陷**，不是字段命名问题。

需要修正，但本轮不修。将来获得文档整改授权后，应明确记录原始证据 ZIP、ZIP 摘要和内部文件路径，不能用新的整改 JSON 代替原始运行记录。

### DEV-02｜R10 旧路径措辞未充分纠正

文件：

`ROI_design_docs/ROI_R10_Change_and_Acceptance.md`

| 行号 | 残留文字 |
|---|---|
| L9 | 沙盒模拟批准/拒绝、应用计划及回执 |
| L10 | 项目/里程碑/角色/依赖/预留/偏差/改期回执已贯通 |
| L25 | 旧模拟批准及模拟应用按钮路径 |
| L40 | 后续追加的全局历史限定 |

当前原型已经阻断这些执行路径，而旧报告局部表述仍容易被当成当前能力。

L40 的全局限定降低了误导风险，但不足以完全消除局部语义冲突。

建议在获得授权后，将 F03、F04 和旧按钮路径明确标识为原始版本历史结果，当前模拟批准路径已经撤回。本轮保留原文件不动。

### DEV-03｜第二轮 diff 存在格式缺陷

文件：

`review/round2_exact_changes.diff`

位置：

```text
R2-H47
L1216–1850
异常行：L1847
```

该行包含：

```diff
-}+  "page_errors_extended": [],
```

原因是原 R10 检查 JSON 没有末尾换行，第二轮生成 diff 时把旧末行和新增加行拼接在了一起。

实测结果：

| 检查 | 结果 |
|---|---|
| 原始 diff 严格重放 | FAIL_REPORTED |
| 内存中拆分该异常行后重放 | PASS_REPORTED |
| 拆分后重建目标字节 | 与第2轮实际目标文件一致 |
| 原始 diff 是否修改 | 否 |

[查看异常差异行的重放证据](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J2_malformed_diff_normalization.json)

这意味着我此前“完整逐字差异”的说法需要限定：**修改内容可以恢复核对，但原始 diff 不是完全可直接重放的标准差异文件。**

### DEV-04｜第3轮测试汇总不具备逐项证据

文件：

`review/round3_local_checks.json`

定位：

```text
/0/actual/branches
/1/actual/branches
```

20个退出分支的汇总列表存在，恢复的执行代码也表明这些列表是在断言成功后产生的。

然而缺少逐项原始观察、执行身份、期望值、点击前后状态、退出状态及日志摘要等绑定信息。

因此，对“退出分支整改实际存在”可以提供本轮自测观察；对“第3轮已经保存完整逐项证据”的表述不能成立。

详见 J8。

## J2.4 是否存在 diff 中登记但当前字节已不存在的条目？

**存在后续轮次替换旧修改的情形，未发现无解释消失的实质性整改。**

| 第2轮差异块 | 当前情况 | 原因 |
|---|---|---|
| R2-H04 | 部分原新增行已不存在 | 第3轮重新生成 R12 MANIFEST，两项文件摘要变化 |
| R2-H45 | 部分原新增行已不存在 | 第3轮进一步统一生命周期分支定义、动作参数及落点 |
| R2-H47 | 部分原新增行已不存在 | 第3轮修正 R10 检查记录位置及24条原始证据引用 |

这三个差异块不应简单按旧新增行是否存在判定失败，因为它们明确受到第3轮后续修改影响。

94个差异块重放结果：

| 来源 | 差异块数量 | 原始差异严格重放匹配 |
|---|---:|---:|
| 第2轮 | 50 | 49 |
| 第3轮 | 44 | 44 |
| 合计 | 94 | 93 |

剩余一块即前述 R2-H47 格式缺陷，不掩盖、不删除。

## J2.5 是否存在当前字节已修改，但两份 diff 都未记录的条目？

这项是本轮特别检查的重点。

实际进行了三组文件字节清单比较：

```text
原始第1轮证据 → 第2轮整改
第2轮整改 → 第3轮整改
原始补交R11包 → 第3轮R11副本
```

发现有18个文件路径事件没有以普通文本 diff 的形式逐字记录。

| 轮次 | 路径事件 | 数量 | 解释 |
|---|---|---:|---|
| 第2轮 | 根 MANIFEST 重新生成 | 1 | 打包校验文件 |
| 第2轮 | 五张截图旧路径删除 | 5 | 历史证据迁移 |
| 第2轮 | 五张截图新路径增加 | 5 | 与旧路径原始字节相等 |
| 第2轮 | diff、整改报告、测试汇总新增 | 3 | 本轮交付元数据 |
| 第3轮 | 根 MANIFEST 重新生成 | 1 | 打包校验文件 |
| 第3轮 | 知识种子恢复 | 1 | 与原 R11 文件字节相等 |
| 第3轮 | diff、整改报告新增 | 2 | 本轮交付元数据 |
| **合计** |  | **18** |  |

原始 R11 ZIP 的新增在差异文件中有二进制新增及摘要记录，不属于未申报的二进制修改。

**在当前获得的基线、原始归档和第3轮工件比较范围内，未发现无法解释的额外实质性文件修改。**

这个结论只适用于已经取得的文件集合；不能外推至仍然缺失的 R08 HTML、原始 Snapshot/Decision 等历史工件。

全部路径级增删改记录：

[下载 J2_inventory.json](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J2_inventory.json)

## J2.6 冻结规范及原始证据校验

| 校验对象 | 校验项 | 失败数 |
|---|---:|---:|
| 第3轮整包 MANIFEST | 66 | 0 |
| 第3轮 R11 MANIFEST | 4 | 0 |
| 第3轮 R12 MANIFEST | 6 | 0 |
| TRS rc2 MANIFEST | 20 | 0 |
| 原始 R11 MANIFEST | 9 | 0 |
| 内嵌原始 R10 MANIFEST | 25 | 0 |

另外执行了直接字节比较：

- TRS rc2 包括 MANIFEST 自身在内的21个文件，与第一轮证据中的对应文件全部相等。
- 五张迁移至历史目录的 R12 截图，与原始位置文件全部相等。
- 原始 R11 ZIP 与补交附件原始字节相等。

原始 R11 ZIP 摘要：

```text
61eb082ab17f1bc1c97bfc03b10c371bd1f185d1c0d2f471578d3d78d21772a9
```

[完整校验输出 J2_manifest_checks.json](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J2_manifest_checks.json)

以上属于开发者字节比较结果，不承担独立复核者的 J9 便利基线复现职责。

---

# J8｜第3轮探针证据形态自审

## J8.1 D12 字段逐项核查

依据：

`TRS_v0.9.0-rc2/D12_Acceptance.md` L3、L66。

被评文件：

`review/round3_local_checks.json`，JSON 路径 `/0`、`/1`。

| D12 所需字段 | 第3轮原记录实际情况 | 缺口 |
|---|---|---|
| test_id | 只有原型 version | 缺逐项 ID |
| WP | 无 | 缺失 |
| protocol/version | version 代表原型轮次 | 缺测试协议版本 |
| source revision | 有 artifact_sha256 | 有版本级 HTML 绑定，无逐项记录 |
| environment/identity | 有浏览器版本及运行环境 | 缺执行身份 |
| expected | 无独立期望表 | 缺失 |
| actual | 有汇总分支列表及两个布尔值 | 缺逐分支实际观察 |
| exit status | node_check=0 | 仅代表语法检查，不是逐分支退出状态 |
| 原始日志/工件摘要 | 有 HTML 摘要 | 缺逐分支原始日志及摘要 |
| time | 有版本级时间 | 缺逐分支时间 |
| limitations | 有汇总限制 | 存在，但不是逐项绑定 |
| executor | 无 | 缺失 |
| independent reviewer | UNASSIGNED | 字段存在，无独立复核 |

**自审判定：FAIL_REPORTED。**

这里判定失败的对象是原证据形态，不是退出分支功能本身。

## J8.2 那10条分支清单是期望值还是实测结果？

本轮找到了第3轮执行脚本：

```text
/tmp/roi3/test.py
```

已原样复制至本轮证据目录。

[查看恢复的第3轮原测试脚本](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/round3_recovered_test.py)

其 SHA-256：

```text
210ef2d08d63dd47ddd88bfdcd067150f47072742037c241ecb41c5c61e12a28
```

原脚本中有以下关键逻辑：

```javascript
let out = [];

for (const [src, targets] of Object.entries(lcBranches)) {
  for (const target of targets) {
    // 设置演练对象源状态
    // 查找并点击对应按钮
    // 检查目标状态和事件
    // 检查终态不可继续推进

    out.push([src, target]);
  }
}
```

`out.push()` 发生在状态及事件断言通过之后。

因此，原记录的 `actual.branches` **不是单纯复制的期望清单，而是脚本成功执行后返回的汇总结果**。

但是仍有两个证据问题：

第一，原测试使用实现中的 `lcBranches` 自身决定应测试哪些边。如果实现遗漏了一条预期分支，测试也可能遗漏同一条分支。因此缺少独立于被测实现的预期分支集合。

第二，输出只保存通过后的分支对，没有保存点击前后完整观察，也没有每一项单独的状态与原始日志。

正确性质应当是：

> 开发者脚本返回的成功分支汇总自述，而不是完整逐项原始测试证据。

## J8.3 第3轮实际执行代码

恢复脚本原文的关键退出分支段如下。为便于阅读调整了代码换行，完整字节原文以附件脚本为准。

```javascript
mode = 'demo';
let out = [];

for (const [src, targets] of Object.entries(lcBranches)) {
  for (const target of targets) {
    let x = LK[0];

    x.state = src;
    x.result = null;
    x.events = [];

    route = 'lifecycle';
    lifecycleId = x.id;
    render();

    let button = Array.from(
      document.querySelectorAll('button')
    ).find(
      b => b.textContent.trim() === '模拟 ' + target
    );

    if (!button)
      throw Error('missing button ' + target + ' at ' + src);

    button.click();

    if (
      x.state !== target ||
      x.events.at(-1).to !== target
    )
      throw Error('wrong target');

    let n = x.events.length;

    lcStep(x.id, target, 'NEXT');

    if (
      x.events.length !== n ||
      x.state !== target
    )
      throw Error('terminal escape');

    out.push([src, target]);
  }
}
```

原脚本同时对 R11、R12 执行了：

```python
subprocess.run(
    ['node', '--check', str(tmp)],
    check=True
)
```

随后使用：

```python
p.set_content(s, wait_until='load')
p.evaluate(...)
```

这里必须纠正我之前可能造成的印象：

**第三轮不是从初始页面开始逐级完成所有真实用户点击路径。**

当时实际采取的是：

1. 直接向演练对象注入源状态。
2. 渲染对应界面。
3. 使用 JavaScript DOM `.click()` 触发分支按钮。
4. 检查状态与事件。
5. 使用 JavaScript 直接调用 `lcStep` 验证终态阻断。

原脚本可追溯，但当时调用该脚本的精确 Shell 命令及完整进程日志未留存。本轮不将推测的命令冒充历史执行记录。

## J8.4 本轮重新执行：逐分支证据补齐

本轮已经在未修改的第3轮 R11、R12 HTML 上重新执行20项退出分支检查。

本次使用固定、独立于原型 `lcBranches` 的预期分支集合，避免旧脚本由实现自身定义测试覆盖范围的问题。

### 本轮预期分支

```python
BRANCHES = [
    ('DEMO-DISCOVERED', 'DEMO-EXPIRED'),
    ('DEMO-SCREENED', 'DEMO-DECLINED'),
    ('DEMO-SCREENED', 'DEMO-EXPIRED'),
    ('DEMO-SELECTED', 'DEMO-EXPIRED'),
    ('DEMO-AUTHORIZED', 'DEMO-TERMINATED'),
    ('DEMO-TEAM_CONFIRMED', 'DEMO-TERMINATED'),
    ('DEMO-ACTIVE', 'DEMO-TERMINATED'),
    ('DEMO-DELIVERED', 'DEMO-TERMINATED'),
    ('DEMO-EVALUATED', 'DEMO-TERMINATED'),
    ('DEMO-REHEARSED', 'DEMO-TERMINATED')
]
```

本轮实际点击使用 Playwright，而不是 JavaScript DOM `.click()`：

```python
button = page.get_by_role(
    'button',
    name='模拟 ' + target,
    exact=True
)

button.click(timeout=3000)
```

完整执行脚本：

[下载 j8_replay.py](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/j8_replay.py)

实际执行命令：

```bash
python /mnt/data/ROI_Round4_Developer_SelfAudit/j8_replay.py \
  /tmp/roi4/r3 \
  /mnt/data/ROI_Round4_Developer_SelfAudit/j8_logs
```

### J8.5 逐分支执行结果

<grid columns={2}>
  <grid-item>
    <card gap={1}>
      <caption>R11 退出分支</caption>
      <title size="2xl" color="success" tabularNums={true}>10/10</title>
      <caption>PASS_REPORTED</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>R12 退出分支</caption>
      <title size="2xl" color="success" tabularNums={true}>10/10</title>
      <caption>PASS_REPORTED</caption>
    </card>
  </grid-item>
</grid>

| test_id | 源状态 → 目标状态 | 实际目标及事件 | 终态阻断 | exit |
|---|---|---|---|---:|
| ROI-R11-R4-EXIT-01 | DEMO-DISCOVERED → DEMO-EXPIRED | 匹配，1事件 | 匹配 | 0 |
| ROI-R11-R4-EXIT-02 | DEMO-SCREENED → DEMO-DECLINED | 匹配，1事件 | 匹配 | 0 |
| ROI-R11-R4-EXIT-03 | DEMO-SCREENED → DEMO-EXPIRED | 匹配，1事件 | 匹配 | 0 |
| ROI-R11-R4-EXIT-04 | DEMO-SELECTED → DEMO-EXPIRED | 匹配，1事件 | 匹配 | 0 |
| ROI-R11-R4-EXIT-05 | DEMO-AUTHORIZED → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R11-R4-EXIT-06 | DEMO-TEAM_CONFIRMED → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R11-R4-EXIT-07 | DEMO-ACTIVE → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R11-R4-EXIT-08 | DEMO-DELIVERED → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R11-R4-EXIT-09 | DEMO-EVALUATED → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R11-R4-EXIT-10 | DEMO-REHEARSED → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R12-R4-EXIT-01 | DEMO-DISCOVERED → DEMO-EXPIRED | 匹配，1事件 | 匹配 | 0 |
| ROI-R12-R4-EXIT-02 | DEMO-SCREENED → DEMO-DECLINED | 匹配，1事件 | 匹配 | 0 |
| ROI-R12-R4-EXIT-03 | DEMO-SCREENED → DEMO-EXPIRED | 匹配，1事件 | 匹配 | 0 |
| ROI-R12-R4-EXIT-04 | DEMO-SELECTED → DEMO-EXPIRED | 匹配，1事件 | 匹配 | 0 |
| ROI-R12-R4-EXIT-05 | DEMO-AUTHORIZED → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R12-R4-EXIT-06 | DEMO-TEAM_CONFIRMED → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R12-R4-EXIT-07 | DEMO-ACTIVE → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R12-R4-EXIT-08 | DEMO-DELIVERED → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R12-R4-EXIT-09 | DEMO-EVALUATED → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |
| ROI-R12-R4-EXIT-10 | DEMO-REHEARSED → DEMO-TERMINATED | 匹配，1事件 | 匹配 | 0 |

全部20项的状态均为 **PASS_REPORTED**，各项均未观察到 pageerror。

上述表格为便于阅读的索引。含逐项 expected、完整 actual、原始日志摘要、真实执行时间及限制的完整表格在：

[**J8.tsv — 全部20条逐分支证据记录**](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/J8.tsv)

[全部20条结构化实际观察 j8_results.json](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/j8_logs/j8_results.json)

每条独立原始 JSON 日志也保存在最终 ZIP 的 `j8_logs/` 中。

### J8.6 一条实际原始证据示例

`ROI-R11-R4-EXIT-01`

原始日志实际记录：

```json
{
  "before": {
    "state": "DEMO-DISCOVERED",
    "events": []
  },
  "selector_count": 1,
  "onclick": "lcStep('DEMO-LC1','DEMO-DISCOVERED','DEMO-EXPIRED')",
  "after_click": {
    "state": "DEMO-EXPIRED",
    "events": [
      {
        "id": "LC-E1",
        "from": "DEMO-DISCOVERED",
        "to": "DEMO-EXPIRED",
        "detail": "教学分支 DEMO-EXPIRED；非 D07 权威迁移，无真实副作用",
        "mode": "SIMULATED",
        "object_id": "DEMO-LC1"
      }
    ],
    "terminal_text": true
  }
}
```

随后尝试 NEXT，实测状态仍是 DEMO-EXPIRED，事件数仍为1。

| 证据字段 | 实际值 |
|---|---|
| test_id | ROI-R11-R4-EXIT-01 |
| expected | DEMO-EXPIRED；一个模拟事件；NEXT不改变状态 |
| actual | 与上述期望匹配 |
| exit_status | 0 |
| time | 2026-12-05T02:32:45.511896+00:00 |
| independent_reviewer | UNASSIGNED |
| status | PASS_REPORTED |

该条原始日志 SHA-256：

```text
143e778e846d7979c0f01909c65546beeaf25c596b0dcde2ed4f2fbf9582c978
```

[查看该条完整原始 JSON](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/j8_logs/ROI-R11-R4-EXIT-01.json)

### J8.7 补测仍然存在的限制

本次补测虽然提高了证据完整性，但仍存在必须明示的边界：

| 项目 | 当前实际情况 |
|---|---|
| 源状态建立 | 直接注入，不是从初始状态逐级完成按钮操作 |
| 退出分支 | Playwright 实际按钮点击 |
| 终态 NEXT | 直接 JavaScript 调用 |
| 外部网络 | 阻断 |
| 加载方式 | set_content，非 file:// |
| 真实 WP 绑定 | UNKNOWN |
| 执行者 | 当前开发者会话，未建立可独立验证的人类执行身份 |
| 独立复核者 | UNASSIGNED |
| exit_status | 本次测试 harness 的逐项结果，不是历史进程退出码 |
| 原历史证据 | 不回填、不覆盖 |
| 完整正负向及旧提案测试 | 未在本轮 J8 补测中重新执行全部历史路径 |
| 生产授权及外部执行 | 未执行 |

因此，本轮补测解决的是**退出分支逐项观察记录不足**的问题，没有验证真实业务生命周期，没有验证独立职责分离，没有证明 P010 或 P016。

---

# 四、完整自审交付包

<card gap={3}>
  <row align=start>
    <icon name="file-text" size="2xl" color="secondary"/>
    <box flex={1}>
      **完整单一 Markdown 自审报告**

      <caption>约76KB，内嵌全部70条 J1、57条 J2、94个差异块、20条 J8记录以及实际执行代码，没有省略表格行。</caption>

      [下载 ROI_Round4_Developer_SelfAudit.md](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit.md)
    </box>
  </row>
  <divider/>
  <row align=start>
    <icon name="archive" size="2xl" color="secondary"/>
    <box flex={1}>
      **完整开发者自审证据 ZIP**

      <caption>37个文件，含全部 TSV、JSON、执行脚本、逐分支原始日志、完整 Markdown 和校验清单。</caption>

      [下载 ROI_Round4_Developer_SelfAudit.zip](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit.zip)
    </box>
  </row>
  <divider/>
  <row align=start>
    <icon name="shield-check" size="xl" color="secondary"/>
    <box flex={1}>
      **新自审证据校验清单**

      [MANIFEST.sha256](sandbox:/mnt/data/ROI_Round4_Developer_SelfAudit/MANIFEST.sha256)
    </box>
  </row>
</card>

本轮自审 ZIP SHA-256：

```text
4605c3950aaa5cae02501bb62e38b0dbe8a6ae4d1200dfca7e33eb19d5a8b7f4
```

自审 MANIFEST SHA-256：

```text
9bc7dac0a35eba55bf80c088c9362ad5ef709ea588d26ff1e253412ab3f0a6cc
```

完整 Markdown SHA-256：

```text
57a52beb480a4a59e4e22b8ac2dae3117268bcfbea664dac5d4f19c8b7a303dd
```

ZIP 完整性检查通过，MANIFEST 所登记的36个文件全部复算匹配。

本轮新增的是自审证据包，不是第4轮整改后的产品包。没有修改第3轮工件。

---

# 五、开发者最终自审结论

| 自审对象 | D12 证据状态 |
|---|---|
| J1 历史记录转录忠实性 | PASS_REPORTED |
| J1 当前工件符合性 | INCONCLUSIVE |
| J2 整改内容存在性 | INCONCLUSIVE |
| J2 原始差异严格可重放性 | FAIL_REPORTED |
| J8 原始探针证据形态 | FAIL_REPORTED |
| J8 本轮20条退出分支补测 | PASS_REPORTED |

J3、J4、J5、J6、J7、J9 不由本开发者裁决。既有治理状态、授权范围、未关闭事项及 HOLD 均未修改。

**本轮最不能自证的部分，是历史检查的真实执行身份、执行命令与当时工件版本之间的完整证据绑定，以及开发者自身是否具备独立性。**

我不认为现有证据足以支持独立复核者直接给出 VERIFIED_PASS。字节一致、记录忠实转录以及新补测通过，可以为独立复核提供便利，但不能替代独立执行、真实身份和完整证据绑定。

这不是对 J3 的裁决，而是开发者对自己所提交证据能力边界的明确声明。
