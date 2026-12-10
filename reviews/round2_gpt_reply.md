# ChatGPT 回复 · ROI 评审第 2 轮（整改回写）

会话: 6b136811-3678-83e9-8470-65ddf28bdb54
抓取方式: 浏览器同源 backend-api
抓取时间: 2026-12-05T02:05:34.742Z
assistant 文本消息数: 3  总字符: 8952

---

我会保留原始证据包不动，在副本中回写五项整改，并生成逐字差异、校验清单和未关闭事项；缺失的真实执行证据不会补造。

附件中实际只有 R10、R12 的独立验收报告和检查 JSON；R11 原始评审 ZIP 在 R12 的旧 MANIFEST 中有引用，但文件缺失。我已在 R12 继承的演练代码中实施整改，R11 独立验收记录仍须补交，不能代造。

# ROI R01–R12 · 第 2 轮整改回写报告

<badge color="warning">PARTIAL · 尚未正式关闭</badge>

本轮已实际修改附件中的工件，而非仅提交整改建议。原始证据 ZIP 保持不变，TRS rc2 冻结规范保持原始字节不变。

**存在一项明确的工件阻断：** 本次附件没有包含 R11 独立原型、验收报告及检查 JSON，只有 R12 中继承的 R11 实现。因此，能够完成 R10、R12 的回写及继承代码的整改，但不能宣称三轮验收文件均已完成整改。

## 一、交付物

<card gap={3}>
  <row align=start>
    <icon name="archive" size="3xl" color="secondary"/>
    <box flex={1} gap=1>
      **第 2 轮完整整改包**
      <caption>修改后工件、TRS 原始规范、逐字差异、整改报告、历史证据及新 MANIFEST</caption>
      [下载完整 ZIP](sandbox:/mnt/data/ROI_R01_R12_Round2_Rectified.zip)
    </box>
  </row>
  <divider/>
  <row align=start>
    <icon name="file-text" size="xl" color="secondary"/>
    <box flex={1}>
      **整改报告**

      [ROI_Round2_Rectification_Report.md](sandbox:/mnt/data/ROI_Round2_Rectification_Report.md)
    </box>
  </row>
  <divider/>
  <row align=start>
    <icon name="file-diff" size="xl" color="secondary"/>
    <box flex={1}>
      **逐字修改证据**
      <caption>所有修改文件的完整前后原文差异，非摘要</caption>
      [ROI_Round2_Exact_Changes.diff](sandbox:/mnt/data/ROI_Round2_Exact_Changes.diff)
    </box>
  </row>
  <divider/>
  <row align=start>
    <icon name="monitor" size="xl" color="secondary"/>
    <box flex={1}>
      **整改后的 R12 交互原型**

      [ROI_R12_Rectified_Prototype.html](sandbox:/mnt/data/ROI_R12_Rectified_Prototype.html)
    </box>
  </row>
</card>

## 二、两处对等更正

| 更正 | 最终处理 |
|---|---|
| Q5 证据词表 | **确认是我的错误。** 原评审稿使用的就是 FAIL_REPORTED，与 D12 一致。撤销第一轮对评审稿的纠错意见。 |
| Q4 指标映射 | 确认为 4 项完全未映射、2 项部分映射，已记录于整改报告。 |

两项更正均已落盘，未修改原始评审稿或 TRS D12。

## 三、五项整改结果

| 编号 | 整改内容 | 本轮结果 |
|---|---|---|
| 1 | 撤回奖金头条数字 | <text color="success" weight="medium">已回写</text> |
| 2 | D12 证据状态及字段 | <text color="warning">PARTIAL</text> |
| 3 | 三轮项目裁决落盘 | <text color="warning">PARTIAL</text> |
| 4 | 生命周期演练纠正 | <text color="warning">R12 已改，R11 原件缺失</text> |
| 5 | ActionProposal 字段与阻断 | <text color="success">R10/R12 已回写</text> |

### 01｜撤回现金奖池数字

修改涉及五份文件：

- `ROI_R12_Snapshot.json`
- `ROI_R12_Market_Evidence.json`
- `ROI_R12_Opportunity_Registry.json`
- `Research_Intelligence_R12_Prototype.html`
- `ROI_R12_Change_and_Acceptance.md`

修改前：

```json
"nominal_cash_subset": {
  "USD": 185000,
  "CNY": 50000
},
"cash_subset_ids": [
  "O016", "O017", "O018", "O021"
]
```

修改后：

```json
"nominal_cash_subset": null,
"cash_subset_ids": [],
"cash_subset_status": "RETRACTED"
```

原型经营驾驶舱、市场趋势及地图奖金统计均撤销对应聚合展示，统一使用以下文字：

> 已撤销：不是有效现金奖池、不是当前可争取额，无对应 metric_id；“选定样本历史及当前名义公布现金额”定义本身亦未获得 metric_id。

没有创建新指标，没有删除单项奖励的历史来源事实。原有 `strict_r12_cash_scheme` 派生判断也同步撤销，防止其他视图继续消费该判断。

五张旧原型截图移入历史证据目录，保持字节不变，不再作为当前版本的界面证明。

### 02｜验收证据纠正

<grid columns={3} gap={2}>
  <grid-item>
    <card gap={1}>
      <caption>R10 历史申报</caption>
      <title size="2xl" color="default" tabularNums={true}>23</title>
      <caption>PASS_REPORTED</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>R12 历史申报</caption>
      <title size="2xl" color="default" tabularNums={true}>25</title>
      <caption>PASS_REPORTED</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>独立验证晋级</caption>
      <title size="2xl" color="default" tabularNums={true}>0</title>
      <caption>VERIFIED_PASS</caption>
    </card>
  </grid-item>
</grid>

R10、R12 检查 JSON 已逐项补齐 D12 要求的字段结构，原始申报内容保存在 `actual` 中。

对于无法从原始工件恢复的事实，明确标注 UNKNOWN；独立复核者统一标记为 `UNASSIGNED`，并列为阻断。

**字段结构补齐不等于证据补齐。** 历史检查未被绑定到整改后的新版本，不能继承为新版本的通过证据。

R10 原有一项 file:// 策略阻断检查保留为 INCONCLUSIVE。R11 缺少原始检查记录，不虚构检查明细。

### 03｜项目裁决落盘

以下内容已写入 R10、R12 各自的验收报告。

| 裁决字段 | 回写内容 |
|---|---|
| verdict | APPROVE_WITH_CONDITIONS |
| approved_scope | 静态设计审阅、只读展示、隔离的本地合成数据演练 |
| blocked_scope | 正式实施交接、真实业务状态写入、Agent 生产执行、外部提交、费用承诺及正式经营结论 |
| 理由 | 原型具有设计验证价值，但尚未满足权威契约与实施验收要求 |
| 证据 | 原始本体、原型、候选台账、历史检查及外部评审 |
| 条件 | 不得将模拟、自评或候选事实晋级为权威运行证据 |
| 复审点 | **2026-12-07** |

R11 适用相同裁决，但独立验收报告尚未回写，不能将其登记为完成。

### 04｜生命周期演练纠正

R12 中继承自 R11 的演练实现已修改。

<card gap={2}>
  <caption>整改后的教学步骤投影</caption>
  <svg viewBox="0 0 340 430" width="100%">
    {#each ["DEMO-DISCOVERED","DEMO-SCREENED","DEMO-SELECTED","DEMO-AUTHORIZED","DEMO-TEAM_CONFIRMED","DEMO-ACTIVE","DEMO-DELIVERED","DEMO-EVALUATED","DEMO-REHEARSED","DEMO-CLOSED"] as s,i}
      <rect x="8" y={8+i*42} width="192" height="29" rx="5" fill="#8795aa" fillOpacity=".12" stroke="#8795aa" strokeOpacity=".6"/>
      <text x="104" y={26+i*42} fontSize="10.5" fill="currentColor" textAnchor="middle">{s}</text>
      {#if i<9}
        <path d={`M104 ${37+i*42} v12 m-3 -4 l3 4 3 -4`} stroke="currentColor" opacity=".55" fill="none"/>
      {/if}
    {/each}
    {#each [{y:22,t:"EXPIRED",ty:22},{y:64,t:"DECLINED",ty:64},{y:106,t:"EXPIRED",ty:106},{y:148,t:"TERMINATED",ty:190}] as b}
      <path d={`M200 ${b.y} H219 V${b.ty} H235`} fill="none" stroke="#b88746" strokeWidth="1.2"/>
      <rect x="235" y={b.ty-12} width="101" height="24" rx="5" fill="#b88746" fillOpacity=".1" stroke="#b88746"/>
      <text x="285" y={b.ty+3} fontSize="9.5" textAnchor="middle" fill="currentColor">{b.t}</text>
    {/each}
    <path d="M200 64 H210 V22 H235 M200 190 H235 M200 232 H220 V190 M200 274 H220 V232 M200 316 H220 V274 M200 358 H220 V316" stroke="#b88746" fill="none" strokeDasharray="3 3"/>
    <text x="285" y="213" fontSize="9" textAnchor="middle" fill="currentColor" opacity=".65">模拟授权后的</text>
    <text x="285" y="226" fontSize="9" textAnchor="middle" fill="currentColor" opacity=".65">未结项阶段</text>
  </svg>
  <caption>右侧退出分支在实际代码中同样使用 DEMO- 前缀；示意图不代表 D07 权威状态机。</caption>
  <divider/>
  <text color="secondary" size="sm">非 D07 权威迁移。不构成 D08 职责分离验证。</text>
</card>

原有状态全部改为演练对象专属名称，补充 DECLINED、EXPIRED、TERMINATED 分支，并阻止退出终态再次推进。

没有创建真实授权对象、独立评测身份或业务状态迁移记录。

### 05｜ActionProposal 契约纠正

修改前：

```javascript
status: 'PROPOSED',
receipt: null
```

修改后：

```javascript
status: 'HOLD',
required_authorization: 'UNKNOWN',
expiry: 'UNKNOWN',
receipt: null
```

R10、R12 的批准及应用入口均增加了授权与有效期 UNKNOWN 的拒绝条件。当前提案不提供可执行状态，包括原来的模拟批准及应用路径。

界面明确显示尚未完成的 R08 契约，包括 `proposal_id`、`state` 的权威字段映射及完整请求约束。

本轮没有用虚构授权或虚构有效期恢复按钮的可执行性。

## 四、本轮实际验证

<card gap={2}>
  <grid columns={3}>
    <grid-item>
      <caption>本地行为探针</caption>
      <title size="2xl" color="success">10/10</title>
    </grid-item>
    <grid-item>
      <caption>Page errors</caption>
      <title size="2xl" color="default">0</title>
    </grid-item>
    <grid-item>
      <caption>独立复核</caption>
      <title size="lg" color="secondary">未执行</title>
    </grid-item>
  </grid>
  <divider/>
  {#each ["R10/R12 JavaScript 语法检查","奖金聚合撤销与空集合检查","生命周期正向与负向演练","生命周期退出分支与终态阻断","无授权提案 HOLD 与字段检查","原型契约缺口提示检查","新 MANIFEST 全文件摘要复算"] as item}
    <row align="center">
      <icon name="check-circle-filled" color="success" size="sm"/>
      <box flex={1}><text size="sm">{item}</text></box>
    </row>
  {/each}
</card>

浏览器验证使用 Chromium `set_content`，外部网络请求被阻断。实际尝试 file:// 加载时受到环境策略限制，因此未宣称 file:// 验收通过。

本轮测试是本地开发侧探针，不是完整逐按钮回归，也不是独立 D12 验收。证据等级仅为 **PASS_REPORTED**。

原始结果保存在整改包 `review/round2_local_checks.json`。

## 五、新 MANIFEST 与交付包摘要

**整包 MANIFEST.sha256 的 SHA-256**

```text
78f94d07b19bb346a71c44bdde2a17f3dd9d71c3763dbc1577a0b3aff729dd4e
```

**ROI_R12_MANIFEST.sha256 的 SHA-256**

```text
2f17b2ea6beaa88394a58e1ea4872a96584259e257967981a5d79fa98d0d3b9d
```

**整改交付 ZIP 的 SHA-256**

```text
2446fb6c9c954194a18b731fd16ad586a25a063c0d580041682f2dcbc0eb6e5e
```

本轮修改了 10 份已有文件，整包 MANIFEST 覆盖 57 个实际文件，不包含 MANIFEST 自身。所有登记摘要均已复算匹配，ZIP 完整性检查通过。

原始 R12 MANIFEST 中引用但实际缺失的 R11 ZIP，已在整改报告中保留原文件名及原始摘要，不隐瞒缺失依赖。

解压后可执行：

```bash
sha256sum -c MANIFEST.sha256

cd ROI_R12_package
sha256sum -c ROI_R12_MANIFEST.sha256
```

## 六、仍未关闭的事项

| 项目 | 当前状态 | 关闭所需证据或授权 |
|---|---|---|
| F07 | PARTIAL | RewardScheme、RewardTier 实例化及奖励关系证据 |
| P010 | NOT_RUN | 合法首次执行成功及重放不重复副作用的实际验证 |
| P016 沙盒 | NOT_APPLICABLE | 仅限禁用外部动作的演练范围 |
| P016 正式执行 | NOT_RUN | 经授权的外部结果未知、查询与恢复测试 |
| R11 工件回写 | BLOCKED | 原始 R11 评审包 |
| 独立评审 | UNASSIGNED | 所有者正式指派独立复核者 |
| 历史执行证据 | BLOCKED | 原执行者提供日志、时间、身份、WP 与版本绑定 |
| R08 完整契约 | PARTIAL | 完整请求、响应及授权有效性契约 |
| WP07 | HOLD | 权利人正式授予公共机会调查范围 |
| Track B 实际投入 | HOLD | 授权及 W1/W2 等前置门禁证据 |

其余 Q4 指标映射缺口、A2–A4 及 TRS 外部业务记录操作专项验收缺口，本轮均未扩大范围处理，也没有隐式关闭。

---

## 七、最终裁决

<box border radius="lg" padding={3} gap={2}>
  <row align="center">
    <text weight="medium">第 2 轮整改整体状态</text>
    <spacer/>
    <badge color="warning">PARTIAL</badge>
  </row>
  <divider/>
  <row>
    <text>限定设计原型</text>
    <spacer/>
    <text color="success" weight="medium">APPROVE_WITH_CONDITIONS</text>
  </row>
  <row>
    <text>正式实施交接</text>
    <spacer/>
    **HOLD**
  </row>
  <row>
    <text>Track B 实际投入</text>
    <spacer/>
    **HOLD**
  </row>
  <row>
    <text>新增执行授权</text>
    <spacer/>
    无
  </row>
  <row>
    <text>复审点</text>
    <spacer/>
    **2026-12-07**
  </row>
</box>

本轮交付的是**已经实施整改、可以逐字核验的工件副本**，不是正式关闭证明。不因代码修改完成、浏览器探针通过或哈希校验成功而解除任何既有治理阻断。
