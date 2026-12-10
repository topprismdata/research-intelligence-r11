# ROI R12 · GPT 设计提案（非验收）

会话：https://chatgpt.com/c/6b136811-3678-83e9-8470-65ddf28bdb54

# ROI R12｜AI-NIE 设计专项评审

**推荐方向 A：从经营仪表盘转向候选机会核验工作台。**

这次不是给原型重新配色，而是重新确定界面的注意力分配原则：用户打开 ROI 后，首先需要知道**哪条机会值得优先核验、为什么、还缺什么证据**，而不是先欣赏市场分布和经营统计。

本轮只提交设计方向与取证计划，不实施成品改造。

## 01｜实际技能调用与 AI-NIE 阅读记录

本轮已实际调用环境中的 Product Design 技能读取工具，以及 GitHub 连接器，不是仅凭技能名称模拟执行。

| 技能或工具 | 实际调用证据 | 使用范围 |
|---|---|---|
| Product Design / `index` | 已读取 SKILL.md | 确定设计评审工作流 |
| Product Design / `audit` | 已读取 SKILL.md | 采用页面证据先于设计判断的评审原则 |
| Product Design / `get-context` | 已读取 SKILL.md | 确定用户任务、设计目标和范围 |
| GitHub `fetch_file` | 四份指定文件均成功返回内容及 Blob SHA | 阅读 AI-NIE 原始规范与案例 |
| 前端自动生成及 Figma 设计 | 未调用 | 本轮不生成成品 |

Product Design 的完整浏览器审计工作流未执行，因此不能宣称已通过该插件的正式设计审计。以下属于基于现有工件的设计专项评审。

### AI-NIE 原文阅读凭据

| 已读取的仓库文件 | Git Blob SHA 前12位 |
|---|---|
| [README.md](https://github.com/topprismdata/ai-nie/blob/main/README.md) | `4a4976fbec46` |
| [ainie-spec/SKILL.md](https://github.com/topprismdata/ai-nie/blob/main/skills/ainie-spec/SKILL.md) | `771abaa296fd` |
| [Dashboard InteractionSpec.json](https://github.com/topprismdata/ai-nie/blob/main/examples/dashboard-command-center/InteractionSpec.json) | `de74e3362d3d` |
| [门店挖掘控制台 REVIEW_LOG.md](https://github.com/topprismdata/ai-nie/blob/main/examples/store-opportunity-console/evidence/review/REVIEW_LOG.md) | `b34b928c9413` |

我认为 AI-NIE 对 ROI 最有价值的不是它的生成模板，而是四项工程约束：

- 先定义任务及关键证据，再决定页面结构。
- 将关联证据绑定到同屏容器，而不是让用户反复切换页面。
- MUST 在设计生成前约束布局，SHOULD 用于生成后的有序精修。
- 以实际视口、交互状态、几何和对比度验证设计，不以设计者自述代替验收。

门店挖掘控制台的 91→95 分案例证明的是该案例完成了特定整改和业主门禁，不构成 ROI 的通过证据。AI-NIE README 自身也明确标注 `SCIENTIFIC_NOT_ESTABLISHED`，不能据此声称本方案已经获得人因实验验证。

## 02｜基于实际页面的诊断

已从第3轮 ZIP 中提取并实际查看历史首屏截图，同时定位第3轮 R12 HTML 原件。

[查看原始首屏截图（1535 × 990）](sandbox:/mnt/data/ROI_design_baseline_ROI_R12_Overview_Preview.png)

<card gap={2}>
  <caption>原首屏注意力分布示意 · 根据实际历史截图重绘，非新原型</caption>
  <svg viewBox="0 0 750 484" width="100%">
    <rect width="750" height="484" rx="5" fill="#e9eff2"/>
    <rect width="92" height="484" fill="#132d3b"/>
    <text x="12" y="25" fill="#fff" fontSize="10" fontWeight="bold">TOPPRISM</text>
    {#each ["总览","市场洞察","机会管理","科研项目","科研团队","经营分析","知识中心","决策中心"] as t,i}
      <rect x="6" y={62+i*20} width="80" height="19" rx="3" fill={i===0?"#315361":"none"}/>
      <text x="16" y={75+i*20} fill="#d7e3e9" fontSize="8">{t}</text>
    {/each}
    <rect x="92" width="515" height="30" fill="#fff"/>
    <text x="103" y="19" fontSize="9" fill="#203c49">科研经营工作台</text>
    <text x="104" y="83" fontSize="16" fontWeight="bold" fill="#203c49">今日经营</text>
    {#each [{v:"24",t:"登记候选"},{v:"35",t:"登记来源"},{v:"2",t:"拟议重点"},{v:"未接入",t:"经营收益"}] as k,i}
      <rect x={104+i*123} y="113" width="119" height="55" fill="#fff" stroke="#aabfc8" rx="2"/>
      <rect x={104+i*123} y="113" width="119" height="2" fill="#7899aa"/>
      <text x={111+i*123} y="129" fontSize="8" fill="#647b89">{k.t}</text>
      <text x={111+i*123} y="151" fontSize="15" fontWeight="bold" fill="#183644">{k.v}</text>
    {/each}
    <rect x="104" y="176" width="263" height="270" fill="#fff" stroke="#b9cad1" rx="2"/>
    <text x="114" y="194" fontSize="10" fill="#203c49" fontWeight="bold">全球机会地图</text>
    <rect x="112" y="217" width="247" height="112" fill="#ecf2f6"/>
    <path d="M124 248l15 -17 40 2 12 12 -17 13 -12 24 -15 -10 -6 -19z M182 277l20 8 -8 30 -12 6 -6 -25z M222 242l15 -14 27 6 12 -5 51 5 22 17 -21 12 -38 -4 -5 17 -17 -10 -16 -20 -20 4z M244 260l24 4 8 17 -14 25 -15 -14z M320 293l21 -7 11 16 -24 8z" fill="#b5c9d4"/>
    <circle cx="168" cy="258" r="5" fill="#2b7495"/>
    <circle cx="308" cy="259" r="4" fill="#2b7495"/>
    <text x="351" y="212" fontSize="9" textAnchor="end" fill="#527388">3 / 24 条</text>
    {#each ["CAD2BIM","Twilio Voice AI","NIH–NASA QuSAFE"] as t,i}
      <line x1="113" x2="357" y1={366+i*22} y2={366+i*22} stroke="#d7e1e7"/>
      <text x="118" y={381+i*22} fontSize="8" fill="#3b718c">{t}</text>
    {/each}
    <rect x="374" y="176" width="221" height="308" fill="#fff" stroke="#b9cad1" rx="2"/>
    <text x="384" y="194" fontSize="10" fontWeight="bold" fill="#203c49">今日行动中心</text>
    {#each ["FrontierOR Challenge","Huawei ICPC Online Challenge 2","Vesuvius Progress Prizes","Dis-Chem Challenge","Google Quantum AI","CAD2BIM","Twilio Voice AI"] as t,i}
      <text x="383" y={220+i*36} fontSize="8" fontWeight="bold" fill="#296785">{t}</text>
      <text x="383" y={231+i*36} fontSize="7" fill="#6b8797">核验资格、规则及奖励口径</text>
      <line x1="382" y1={241+i*36} x2="587" y2={241+i*36} stroke="#d5dfe5"/>
    {/each}
    <rect x="607" width="143" height="484" fill="#fff" stroke="#c2d0d7"/>
    <text x="618" y="19" fontSize="10" fontWeight="bold" fill="#203c49">Agent Workspace</text>
    <text x="618" y="31" fontSize="8" fill="#708997">离线查询 · 执行端未连接</text>
    {#each ["统计候选机会","列出重点机会","检查数据缺口"] as t,i}
      <rect x="615" y={103+i*23} width="128" height="19" rx="2" fill="none" stroke="#c7d4dc"/>
      <text x="622" y={116+i*23} fontSize="8" fill="#365d74">{t}</text>
    {/each}
    <rect x="101" y="110" width="496" height="61" fill="none" stroke="#b17a3a" strokeWidth="2" strokeDasharray="5 3"/>
    <rect x="102" y="174" width="267" height="274" fill="none" stroke="#b17a3a" strokeWidth="2" strokeDasharray="5 3"/>
    <rect x="605" y="1" width="144" height="482" fill="none" stroke="#b17a3a" strokeWidth="2" strokeDasharray="5 3"/>
    {#each [{x:110,y:107,n:"1"},{x:110,y:170,n:"2"},{x:614,y:52,n:"3"},{x:382,y:170,n:"4"}] as p}
      <circle cx={p.x} cy={p.y} r="10" fill="#9d642c"/>
      <text x={p.x} y={p.y+3.5} fontSize="10" fontWeight="bold" fill="white" textAnchor="middle">{p.n}</text>
    {/each}
  </svg>
</card>

| 位置 | 实际设计问题 | 处置方向 |
|---|---|---|
| ① KPI | 四张卡同等面积、字号和强调程度，未接入的收益也占用完整卡片 | 合并为紧凑经营摘要 |
| ② 地图 | 仅3/24条具有组织地域证据，却占据中央工作区约一半宽度 | 下沉到市场洞察 |
| ③ Agent | 离线查询常驻约293px宽侧栏，大部分空间闲置 | 默认收起，按记录调用 |
| ④ 行动中心 | 每条重复显示核验建议，未突出资格缺口、截止时区和具体证据 | 重构为可扫描、可筛选的核验队列 |

原页面值得保留的是深色导航、克制的低饱和配色，以及候选台账与演示沙盒的显式区分。

真正的问题是：**统计、地图、工具和任务争夺同一层视觉注意力，而证据没有获得自己的主要工作空间。**

本次只完成历史截图检查，尚未重新渲染第三轮全部页面，因此不能将以上判断扩大为完整交互审计。

## 03｜两个设计方向

<grid columns={2} gap={3}>
  <grid-item>
    <box border radius="lg" padding={2} gap={2}>
      <svg viewBox="0 0 300 205" width="100%">
        <rect width="300" height="205" rx="4" fill="#e9edf0"/>
        <rect width="29" height="205" fill="#19313e"/>
        {#each Array.from({length:8}) as _,i}
          <rect x="9" y={24+i*20} width="10" height="9" rx="2" fill="#829daa"/>
        {/each}
        <rect x="29" width="271" height="22" fill="#fff"/>
        <text x="39" y="14" fill="#304756" fontSize="7.5">今日经营 / 候选核验</text>
        <rect x="36" y="28" width="258" height="19" rx="2" fill="#dce5ea"/>
        <text x="44" y="40" fontSize="7.5" fill="#374f5d">24 候选 · 24 资格待确认 · HOLD</text>
        <rect x="36" y="54" width="150" height="145" fill="#fff" stroke="#bac9d1"/>
        <rect x="191" y="54" width="103" height="145" fill="#fff" stroke="#bac9d1"/>
        <text x="43" y="66" fontSize="8.5" fill="#193b50" fontWeight="bold">待核验队列</text>
        <text x="199" y="66" fontSize="8.5" fill="#193b50" fontWeight="bold">证据详情</text>
        <rect x="40" y="83" width="142" height="17" fill="#e1edf4"/>
        <rect x="40" y="83" width="2" height="17" fill="#39779b"/>
        {#each Array.from({length:6}) as _,i}
          <rect x="46" y={87+i*17} width="63" height="3" rx="1" fill="#647d8e"/>
          <rect x="119" y={87+i*17} width="25" height="3" rx="1" fill="#a0b0ba"/>
          <rect x="154" y={86+i*17} width="22" height="5" rx="1" fill="#e3d0ad"/>
          <line x1="44" x2="180" y1={99+i*17} y2={99+i*17} stroke="#e0e6e9"/>
        {/each}
        <rect x="198" y="77" width="87" height="22" rx="2" fill="#f1e6d2"/>
        <text x="203" y="90" fill="#8b602c" fontSize="7">资格待确认</text>
        {#each ["截止时间 / 时区","证据来源","缺失项","阻断原因"] as t,i}
          <text x="199" y={112+i*21} fontSize="7" fill="#526d7c">{t}</text>
          <rect x="199" y={116+i*21} width={70-i*6} height="3" fill="#c3d0d8"/>
        {/each}
      </svg>
      **A｜任务队列优先**

      左侧筛选候选，右侧核对证据。首页就是实际工作入口。
      <caption>结构性重设计 · 推荐</caption>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="lg" padding={2} gap={2}>
      <svg viewBox="0 0 300 205" width="100%">
        <rect width="300" height="205" rx="4" fill="#e9edf0"/>
        <rect width="29" height="205" fill="#19313e"/>
        {#each Array.from({length:8}) as _,i}
          <rect x="9" y={24+i*20} width="10" height="9" rx="2" fill="#829daa"/>
        {/each}
        <rect x="29" width="271" height="22" fill="#fff"/>
        <text x="39" y="14" fill="#304756" fontSize="7.5">今日经营 / 经营总览</text>
        {#each ["24","35","2"] as t,i}
          <rect x={36+i*87} y="29" width="82" height="28" fill="#fff" stroke="#c6d1d8"/>
          <text x={44+i*87} y="47" fontWeight="bold" fontSize="12" fill="#355063">{t}</text>
        {/each}
        <rect x="36" y="63" width="175" height="136" fill="#fff" stroke="#bac9d1"/>
        <text x="44" y="76" fontSize="8.5" fontWeight="bold" fill="#193b50">今日行动中心</text>
        {#each Array.from({length:6}) as _,i}
          <rect x="44" y={86+i*17} width={94-(i%3)*10} height="4" fill="#7894a4"/>
          <rect x="44" y={93+i*17} width="65" height="3" fill="#c2d0d8"/>
          <line x1="44" x2="203" y1={100+i*17} y2={100+i*17} stroke="#e0e6e9"/>
        {/each}
        <rect x="217" y="63" width="77" height="68" fill="#fff" stroke="#bac9d1"/>
        <text x="223" y="75" fontSize="7.5" fill="#355063">地域概览</text>
        <path d="M222 89l12 -6 12 8 -8 17 -7 -9z M253 86l15 -5 20 7 -5 9 -10 -2 -8 13 -9 -13z" fill="#b6cbd5"/>
        <text x="223" y="122" fill="#6c8390" fontSize="7">3 / 24 条</text>
        <rect x="217" y="137" width="77" height="62" fill="#fff" stroke="#bac9d1"/>
        <text x="224" y="150" fontSize="7.5" fill="#355063">证据缺口摘要</text>
        <rect x="224" y="160" width="61" height="3" fill="#a3b6c0"/>
        <rect x="224" y="172" width="41" height="3" fill="#a3b6c0"/>
      </svg>
      **B｜轻量经营总览**

      延续指标和总览结构，将地图及 Agent 降为辅助工具。
      <caption>改造范围较小</caption>
    </box>
  </grid-item>
</grid>

| 比较维度 | A 任务队列 | B 保留总览 |
|---|---|---|
| 找出优先核验对象 | 直接 | 需要进一步进入列表 |
| 资格与证据同屏 | 核心结构 | 通常需要下钻 |
| 经营全局感知 | 紧凑摘要 | 较强 |
| 注意力集中 | 强 | 中等 |
| 对原实现改动 | 较大 | 较小 |
| 与当前数据成熟度匹配 | 高 | 一般 |

**推荐 A，不推荐仅采用 B 做视觉修补。**

B 适合未来拥有大量真实执行、成本、奖励及团队数据之后的经营驾驶舱。当前 ROI 的主要任务仍是候选核验，A 更符合实际工作阶段。

---

## 04｜三个相连的核心状态

<box border radius="lg" padding={3} gap={2}>
  <row align="center">
    <box background="surface-secondary" radius="md" padding={2} flex={1}>
      <caption>01 · 发现任务</caption>
      **今日经营**
      <text size="sm">哪些候选应先核验？</text>
    </box>
    <icon name="chevron-right" color="secondary"/>
    <box background="surface-secondary" radius="md" padding={2} flex={1}>
      <caption>02 · 比较筛选</caption>
      **候选列表**
      <text size="sm">哪条记录值得深入？</text>
    </box>
    <icon name="chevron-right" color="secondary"/>
    <box background="surface-secondary" radius="md" padding={2} flex={1}>
      <caption>03 · 核对事实</caption>
      **证据详情**
      <text size="sm">证据是否充分？</text>
    </box>
  </row>
  <caption>这是页面交互状态，不是 Opportunity 或 ResearchProject 权威生命周期。</caption>
</box>

| 状态 | 主内容 | 核心交互 |
|---|---|---|
| 今日经营 | 待核验任务、临近截止、关键缺口 | 进入带筛选条件的候选列表 |
| 候选列表 | 24条候选、资格、截止日期、奖励口径 | 选择记录，右侧证据同步更新 |
| 证据详情 | 原始来源、核验时间、支持范围、未知项及阻断 | 展开来源、查看完整证据、按需打开 Agent |

候选列表默认提供临近截止与资格缺口的核验排序，而不是未经授权的机会投资排名。返回列表时保留筛选条件、选中记录、滚动位置及键盘焦点。

### 推荐文字线框

<card gap={0} padding={2}>
  <box background="#142c3a" theme="dark" padding={3} radius={{topLeft:"6px",topRight:"6px"}}>
    <row align="center">
      <icon name="hexagon" size="lg"/>
      **TOPPRISM / Research Intelligence**
      <spacer/>
      <text size="xs">候选台账 · 只读</text>
    </row>
  </box>
  <box theme="light" background="#f1f4f6" padding={2} gap={2}>
    <row align="center">
      <box flex={1} gap=1>
        <caption>今日经营 / 候选核验</caption>
        <title size="xl">待核验机会</title>
      </box>
      <box border padding={1} radius="sm">
        <row align="center" gap={1}>
          <icon name="bot" size="sm"/>
          <text size="xs">Agent</text>
        </row>
      </box>
    </row>
    <row gap={2} align="center" wrap="wrap">
      <title size="2xl" color="#243c4d" tabularNums={true}>24</title>
      <text size="sm">登记候选</text>
      <divider/>
      <text size="sm" color="#865b20">24 条资格待确认</text>
      <spacer/>
      <caption>快照 2026-12-05</caption>
    </row>
    <box background="#fff" padding={2} radius="sm" gap={1}>
      <row align="center">
        <icon name="lock" color="#956524" size="sm"/>
        <text size="sm" weight="medium">Track B：HOLD · 尚无执行授权</text>
      </row>
    </box>
    <grid columns={5} gap={2}>
      <grid-item span={3}>
        <box background="#fff" border radius="sm" padding={2} gap={2}>
          <row align="center">
            **核验队列**
            <spacer/>
            <icon name="list-filter" size="sm"/>
          </row>
          <row gap={1} wrap="wrap">
            <box border radius="sm" padding={1}><text size="xs">截止时间 <icon name="arrow-down" size="xs"/></text></box>
            <box border radius="sm" padding={1}><text size="xs">资格待确认</text></box>
          </row>
          <row background="#eef2f4" padding={1}>
            <box flex={2}><caption>候选机会</caption></box>
            <box flex={1}><caption>截止</caption></box>
          </row>
          {#each [{n:"Dis-Chem Challenge",d:"12-13",s:false},{n:"Huawei ICPC",d:"12-22",s:true},{n:"FrontierOR Challenge",d:"12-27",s:false},{n:"Vesuvius Progress Prizes",d:"12-31",s:false}] as item}
            <row background={item.s?"#e1edf5":"#ffffff"} padding={2} gap={1} align="start">
              <box flex={2} gap=1>
                <text size="sm" weight={item.s?"medium":"normal"} color="#25465a">{item.n}</text>
                <text size="xs" color="#875e28">资格待确认</text>
              </box>
              <box flex={1} gap=1>
                <text size="sm" tabularNums={true}>{item.d}</text>
                <caption>时区待核</caption>
              </box>
            </row>
            <divider color="#e5ebef"/>
          {/each}
          <caption>示意节选 · 实际显示按原台账字段绑定</caption>
        </box>
      </grid-item>
      <grid-item span={2}>
        <box background="#fff" border radius="sm" padding={2} gap={2}>
          <caption>选中记录 / O002</caption>
          <title size="lg" color="#243e51">Huawei ICPC</title>
          <badge color="warning">资格待确认</badge>
          <divider/>
          <caption>外部截止节点</caption>
          **2026-12-22**
          <text size="xs" color="#875e28">精确时间及原始时区待核验</text>
          <divider/>
          <caption>关键核验问题</caption>
          <text size="sm">参赛主体资格</text>
          <text size="sm">自动提交规则</text>
          <divider/>
          <caption>来源证据</caption>
          <row align="center">
            <icon name="file-text" size="sm" color="#326684"/>
            <box flex={1}>
              <text color="#326684" size="sm">来源记录</text>
              <caption>原文 · 核验日期</caption>
            </box>
            <icon name="chevron-right" size="xs"/>
          </row>
          <divider/>
          <caption>当前阻断</caption>
          <text size="sm">不能据此认定可参赛或可执行</text>
          <box border radius="sm" padding={2}>
            <row justify="center" align="center">
              <icon name="message-square" size="sm"/>
              <text size="xs">询问此记录 · 离线</text>
            </row>
          </box>
        </box>
      </grid-item>
    </grid>
  </box>
  <caption>方向 A 的低保真文字线框；并非渲染后的 HTML，也不是实际运行证据。</caption>
</card>

---

## 05｜视觉设计规范

设计语言定位为**专业研究工作台，而非通用 SaaS 卡片仪表盘**。保留此前偏好的低饱和、多层信息结构，但不以装饰性立体效果牺牲阅读效率。

<grid columns={2} gap={3}>
  <grid-item>
    <box gap={2}>
      **配色**

      {#each [{c:"#132D3B",t:"导航 / 深墨蓝"},{c:"#F3F5F7",t:"工作区背景"},{c:"#FFFFFF",t:"证据工作面"},{c:"#253746",t:"正文主色"},{c:"#28658A",t:"选中 / 可交互"},{c:"#94621F",t:"未知 / 待核验"},{c:"#A33236",t:"失败 / 明确阻断"}] as item}
        <row align="center">
          <box size="25px" radius="sm" background={item.c} border/>
          <box flex={1}>
            <text size="sm">{item.t}</text>
            <caption>{item.c}</caption>
          </box>
        </row>
      {/each}
    </box>
  </grid-item>
  <grid-item>
    <box gap={2}>
      **中文排版**
      <box border radius="md" padding={3} gap={2}>
        <text size="xs" color="secondary">24–28px / 页面标题</text>
        <title size="2xl">候选机会核验</title>
        <divider/>
        <caption>16–18px / 区域标题</caption>
        <title size="md">规则与资格证据</title>
        <divider/>
        <caption>13–14px / 正文与表格</caption>
        待确认参赛主体资格
        <divider/>
        <caption>12px / 最小关键信息字号</caption>
        <text size="xs">来源日期 · 原始时区未知</text>
      </box>
    </box>
  </grid-item>
</grid>

| 设计要素 | 拟定规范 |
|---|---|
| 字体 | PingFang SC / Noto Sans SC / 系统无衬线回退；数字采用等宽数字 |
| 页面层级 | 深色导航、浅灰工作区、白色内容面、细线分隔 |
| 间距 | 4 / 8 / 12 / 16 / 24 / 32px |
| 表格密度 | 常规行高48–52px，两行信息采用56px；冻结表头 |
| 圆角 | 4–6px，避免大圆角卡片墙 |
| 图标 | 仅用于导航、筛选、来源、状态及明确动作 |
| 日期 | 统一日期格式，时区及精确时间不得推测 |
| Agent | 默认关闭；记录绑定，离线限制常驻显示 |
| 图表 | 只在具有真实分析任务时使用，不添加装饰性图表 |

以上尺寸和色彩是本项目拟议设计参数，并非已经通过 AI-NIE 门禁的实测值。

### 响应式断点

| 视口宽度 | 页面布局 |
|---|---|
| ≥1440px | 184–200px导航 + 弹性候选表 + 380–440px证据面板 |
| 1200–1439px | 紧凑导航 + 双栏工作区，保留关键证据同屏 |
| 1024–1199px | 图标导航；记录证据采用可展开区域 |
| 768–1023px | 列表与详情切换，关键证据摘要固定显示 |
| ≤767px | 单列阅读，记录标题、资格、截止及阻断置顶 |

狭窄视口不能通过隐藏资格或截止时间来实现“无溢出”。必须重排关键字段，复杂表格只允许局部受控滚动。

## 06｜空态、未知与 HOLD 的表现

<grid columns={2} gap={2}>
  <grid-item>
    <box border radius="md" padding={3} gap={2}>
      <icon name="search-x" color="secondary" size="xl"/>
      **没有符合筛选条件的记录**
      <text size="sm" color="secondary">调整资格或截止时间筛选，当前候选台账未被修改。</text>
      <text size="sm" color="#326b91">清除筛选条件</text>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="md" padding={3} gap={2}>
      <icon name="database" color="secondary" size="xl"/>
      **数据尚未接入**
      <text size="sm" color="secondary">当前无法计算实际成本及经营收益，不代表收益为零。</text>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="md" padding={3} gap={2}>
      <icon name="file-question" color="#94621f" size="xl"/>
      **证据不足**
      <text size="sm">截止时区未核验，不能计算精确剩余时间。</text>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="md" padding={3} gap={2}>
      <icon name="lock" color="#94621f" size="xl"/>
      **HOLD · 执行受阻**
      <text size="sm">未取得执行授权。可查看记录与现有证据，不可报名或提交。</text>
    </box>
  </grid-item>
</grid>

四种状态必须明确区分，不能统一显示为“暂无数据”，更不能使用绿色成功标记暗示已具备参赛资格。

---

## 07｜AI-NIE MUST / SHOULD 清单及取证计划

下面是本轮建议提交所有者确认的项目级设计约束。尚未经过 AI-NIE 规则库检索及确定性编译，不冒充仓库中已注册的规则 ID。

{@body const checks=[["M01","首屏任务队列优先","1535×990及1440×900前后实际截图"],["M02","资格、截止、时区、来源与阻断同屏","DOM容器绑定及截图几何检查"],["M03","候选与DEMO隔离，HOLD保持","负向动作、数据隔离与状态检查"],["M04","Agent默认关闭，绑定当前记录","切换记录后的上下文检查"],["M05","键盘可完成筛选、选中、下钻及返回","Tab / Enter / Esc与焦点恢复记录"],["M06","正常文字对比度≥4.5:1，大字≥3:1","实际渲染前景与背景色检测"],["M07","所有指定视口无页面横向溢出","scrollWidth、可见区域及裁切检查"],["M08","空态、未知、未接入及HOLD语义独立","四类状态实际截图"],["M09","冻结工件及业务数据不变","修改前后文件摘要及业务数据比较"],["S01","减少等权卡片和重复信息","首屏前后对照"],["S02","常规表格行高48–52px","实际行高与阅读密度检查"],["S03","地图迁至市场洞察并标明覆盖分母","地图页截图及3/24口径核对"],["S04","统一中文排版、间距、令牌和图标","CSS令牌引用审计"],["S05","降低任务路径切换次数","固定任务轨迹前后比较"]]}
<card gap={2}>
  <row align="center">
    **设计专项验收清单**
    <spacer/>
    <caption>全部 NOT_RUN</caption>
  </row>
  {#each checks as c,i}
    {#if i===0 || i===9}
      <box background="surface-secondary" padding={2} radius="sm">
        **{i===0?"MUST · 生成前硬约束":"SHOULD · 生成后精修目标"}**
      </box>
    {/if}
    <row align="start">
      <icon name="square" color="secondary" size="sm"/>
      <box flex={1} gap=1>
        <text size="sm" weight="medium">{c[0]} · {c[1]}</text>
        <caption>取证：{c[2]}</caption>
      </box>
    </row>
  {/each}
</card>

### 实际取证矩阵

选定方向后，应使用同一浏览器、同一数据快照、相同缩放比例及字体环境，先捕获未经修改的第三轮原型，再捕获独立设计副本。

| 验收场景 | 取证要求 |
|---|---|
| 今日经营 | 原页面与新页面同视口截图 |
| 候选列表 | 同筛选、同排序、同记录集截图 |
| 单条证据详情 | 同一候选的完整证据截图 |
| Agent 展开 | 绑定记录、上下文及离线说明 |
| 键盘操作 | 实际键盘轨迹、焦点环及返回焦点 |
| 狭窄视口 | 1280×720、1024×768、834×1194、390×844 |
| 空态及 HOLD | 实际触发状态，不使用静态假截图 |
| 对比度与几何 | 元素级原始检测结果、失败项与截图对应 |

每份证据须绑定原型摘要、测试命令、浏览器环境、视口、预期结果及实际观察。设计美观程度另行评审，不用浏览器无报错替代视觉质量。

## 08｜AI-NIE 三项技能的实施边界

| AI-NIE 技能 | 本轮使用情况 | 选定方向后的职责 |
|---|---|---|
| `ainie-spec` | 已读取原始技能，应用任务、证据同屏与MUST/SHOULD设计原则；CLI未运行 | 编译 GovernanceFacts、TaskContract、四层 InteractionSpec |
| `ainie-proto` | NOT_RUN | 基于通过门禁的规格生成独立设计副本，不覆盖R12 |
| `ainie-audit` | NOT_RUN | 执行静态、运行时、几何、对比度、注意力及交互检查 |

其中 `ainie-spec` 要求的治理裁决、R5 模式检索、契约验证，以及 README 所述9项 MUST 注意力探针和外部盲评，均未实际运行，状态全部为 **NOT_RUN**。

本轮实际取得的是仓库规范、历史页面视觉证据和设计提案，不是机器编译后的 InteractionSpec，也没有生成任何 ROI 设计验收分数。

---

## 09｜请确认设计方向

{@body const [direction,setDirection]=DIL.useState("A")}
<card gap={3}>
  <radio-group direction="col" value={direction} onChange={setDirection}>
    <radio value="A">
      **A｜候选机会核验工作台**
      <caption>任务优先、列表与证据同屏、Agent按需调用。</caption>
    </radio>
    <radio value="B">
      **B｜经营总览精修**
      <caption>保留整体结构，降低地图和Agent的视觉权重。</caption>
    </radio>
  </radio-group>
  <divider/>
  <button block onClick={()=>GenUI.issueNewTurn("选择设计方向 "+direction+"。下一步仅开展 AI-NIE 设计规格及取证工作，使用独立设计副本，不覆盖冻结原型及 MANIFEST，不改变业务数据、权限和 HOLD。")}>确认设计方向 {direction}</button>
</card>

**我的建议是选 A。** 将 ROI 的高级感建立在任务聚焦、信息密度、清晰的证据关系与稳定的交互结构上，而不是依赖更多卡片、更大的地图或者更复杂的视觉装饰。

本轮没有修改冻结原型、MANIFEST、业务数据及权限，没有实施成品改造，正式实施交接及 Track B 的 HOLD 保持不变。

## 02｜基于实际页面的诊断

已从第3轮 ZIP 中提取并实际查看历史首屏截图，同时定位第3轮 R12 HTML 原件。

[查看原始首屏截图（1535 × 990）](sandbox:/mnt/data/ROI_design_baseline_ROI_R12_Overview_Preview.png)

<card gap={2}>
  <caption>原首屏注意力分布示意 · 根据实际历史截图重绘，非新原型</caption>
  <svg viewBox="0 0 750 484" width="100%">
    <rect width="750" height="484" rx="5" fill="#e9eff2"/>
    <rect width="92" height="484" fill="#132d3b"/>
    <text x="12" y="25" fill="#fff" fontSize="10" fontWeight="bold">TOPPRISM</text>
    {#each ["总览","市场洞察","机会管理","科研项目","科研团队","经营分析","知识中心","决策中心"] as t,i}
      <rect x="6" y={62+i*20} width="80" height="19" rx="3" fill={i===0?"#315361":"none"}/>
      <text x="16" y={75+i*20} fill="#d7e3e9" fontSize="8">{t}</text>
    {/each}
    <rect x="92" width="515" height="30" fill="#fff"/>
    <text x="103" y="19" fontSize="9" fill="#203c49">科研经营工作台</text>
    <text x="104" y="83" fontSize="16" fontWeight="bold" fill="#203c49">今日经营</text>
    {#each [{v:"24",t:"登记候选"},{v:"35",t:"登记来源"},{v:"2",t:"拟议重点"},{v:"未接入",t:"经营收益"}] as k,i}
      <rect x={104+i*123} y="113" width="119" height="55" fill="#fff" stroke="#aabfc8" rx="2"/>
      <rect x={104+i*123} y="113" width="119" height="2" fill="#7899aa"/>
      <text x={111+i*123} y="129" fontSize="8" fill="#647b89">{k.t}</text>
      <text x={111+i*123} y="151" fontSize="15" fontWeight="bold" fill="#183644">{k.v}</text>
    {/each}
    <rect x="104" y="176" width="263" height="270" fill="#fff" stroke="#b9cad1" rx="2"/>
    <text x="114" y="194" fontSize="10" fill="#203c49" fontWeight="bold">全球机会地图</text>
    <rect x="112" y="217" width="247" height="112" fill="#ecf2f6"/>
    <path d="M124 248l15 -17 40 2 12 12 -17 13 -12 24 -15 -10 -6 -19z M182 277l20 8 -8 30 -12 6 -6 -25z M222 242l15 -14 27 6 12 -5 51 5 22 17 -21 12 -38 -4 -5 17 -17 -10 -16 -20 -20 4z M244 260l24 4 8 17 -14 25 -15 -14z M320 293l21 -7 11 16 -24 8z" fill="#b5c9d4"/>
    <circle cx="168" cy="258" r="5" fill="#2b7495"/>
    <circle cx="308" cy="259" r="4" fill="#2b7495"/>
    <text x="351" y="212" fontSize="9" textAnchor="end" fill="#527388">3 / 24 条</text>
    {#each ["CAD2BIM","Twilio Voice AI","NIH–NASA QuSAFE"] as t,i}
      <line x1="113" x2="357" y1={366+i*22} y2={366+i*22} stroke="#d7e1e7"/>
      <text x="118" y={381+i*22} fontSize="8" fill="#3b718c">{t}</text>
    {/each}
    <rect x="374" y="176" width="221" height="308" fill="#fff" stroke="#b9cad1" rx="2"/>
    <text x="384" y="194" fontSize="10" fontWeight="bold" fill="#203c49">今日行动中心</text>
    {#each ["FrontierOR Challenge","Huawei ICPC Online Challenge 2","Vesuvius Progress Prizes","Dis-Chem Challenge","Google Quantum AI","CAD2BIM","Twilio Voice AI"] as t,i}
      <text x="383" y={220+i*36} fontSize="8" fontWeight="bold" fill="#296785">{t}</text>
      <text x="383" y={231+i*36} fontSize="7" fill="#6b8797">核验资格、规则及奖励口径</text>
      <line x1="382" y1={241+i*36} x2="587" y2={241+i*36} stroke="#d5dfe5"/>
    {/each}
    <rect x="607" width="143" height="484" fill="#fff" stroke="#c2d0d7"/>
    <text x="618" y="19" fontSize="10" fontWeight="bold" fill="#203c49">Agent Workspace</text>
    <text x="618" y="31" fontSize="8" fill="#708997">离线查询 · 执行端未连接</text>
    {#each ["统计候选机会","列出重点机会","检查数据缺口"] as t,i}
      <rect x="615" y={103+i*23} width="128" height="19" rx="2" fill="none" stroke="#c7d4dc"/>
      <text x="622" y={116+i*23} fontSize="8" fill="#365d74">{t}</text>
    {/each}
    <rect x="101" y="110" width="496" height="61" fill="none" stroke="#b17a3a" strokeWidth="2" strokeDasharray="5 3"/>
    <rect x="102" y="174" width="267" height="274" fill="none" stroke="#b17a3a" strokeWidth="2" strokeDasharray="5 3"/>
    <rect x="605" y="1" width="144" height="482" fill="none" stroke="#b17a3a" strokeWidth="2" strokeDasharray="5 3"/>
    {#each [{x:110,y:107,n:"1"},{x:110,y:170,n:"2"},{x:614,y:52,n:"3"},{x:382,y:170,n:"4"}] as p}
      <circle cx={p.x} cy={p.y} r="10" fill="#9d642c"/>
      <text x={p.x} y={p.y+3.5} fontSize="10" fontWeight="bold" fill="white" textAnchor="middle">{p.n}</text>
    {/each}
  </svg>
</card>

| 位置 | 实际设计问题 | 处置方向 |
|---|---|---|
| ① KPI | 四张卡同等面积、字号和强调程度，未接入的收益也占用完整卡片 | 合并为紧凑经营摘要 |
| ② 地图 | 仅3/24条具有组织地域证据，却占据中央工作区约一半宽度 | 下沉到市场洞察 |
| ③ Agent | 离线查询常驻约293px宽侧栏，大部分空间闲置 | 默认收起，按记录调用 |
| ④ 行动中心 | 每条重复显示核验建议，未突出资格缺口、截止时区和具体证据 | 重构为可扫描、可筛选的核验队列 |

原页面值得保留的是深色导航、克制的低饱和配色，以及候选台账与演示沙盒的显式区分。

真正的问题是：**统计、地图、工具和任务争夺同一层视觉注意力，而证据没有获得自己的主要工作空间。**

本次只完成历史截图检查，尚未重新渲染第三轮全部页面，因此不能将以上判断扩大为完整交互审计。

## 03｜两个设计方向

<grid columns={2} gap={3}>
  <grid-item>
    <box border radius="lg" padding={2} gap={2}>
      <svg viewBox="0 0 300 205" width="100%">
        <rect width="300" height="205" rx="4" fill="#e9edf0"/>
        <rect width="29" height="205" fill="#19313e"/>
        {#each Array.from({length:8}) as _,i}
          <rect x="9" y={24+i*20} width="10" height="9" rx="2" fill="#829daa"/>
        {/each}
        <rect x="29" width="271" height="22" fill="#fff"/>
        <text x="39" y="14" fill="#304756" fontSize="7.5">今日经营 / 候选核验</text>
        <rect x="36" y="28" width="258" height="19" rx="2" fill="#dce5ea"/>
        <text x="44" y="40" fontSize="7.5" fill="#374f5d">24 候选 · 24 资格待确认 · HOLD</text>
        <rect x="36" y="54" width="150" height="145" fill="#fff" stroke="#bac9d1"/>
        <rect x="191" y="54" width="103" height="145" fill="#fff" stroke="#bac9d1"/>
        <text x="43" y="66" fontSize="8.5" fill="#193b50" fontWeight="bold">待核验队列</text>
        <text x="199" y="66" fontSize="8.5" fill="#193b50" fontWeight="bold">证据详情</text>
        <rect x="40" y="83" width="142" height="17" fill="#e1edf4"/>
        <rect x="40" y="83" width="2" height="17" fill="#39779b"/>
        {#each Array.from({length:6}) as _,i}
          <rect x="46" y={87+i*17} width="63" height="3" rx="1" fill="#647d8e"/>
          <rect x="119" y={87+i*17} width="25" height="3" rx="1" fill="#a0b0ba"/>
          <rect x="154" y={86+i*17} width="22" height="5" rx="1" fill="#e3d0ad"/>
          <line x1="44" x2="180" y1={99+i*17} y2={99+i*17} stroke="#e0e6e9"/>
        {/each}
        <rect x="198" y="77" width="87" height="22" rx="2" fill="#f1e6d2"/>
        <text x="203" y="90" fill="#8b602c" fontSize="7">资格待确认</text>
        {#each ["截止时间 / 时区","证据来源","缺失项","阻断原因"] as t,i}
          <text x="199" y={112+i*21} fontSize="7" fill="#526d7c">{t}</text>
          <rect x="199" y={116+i*21} width={70-i*6} height="3" fill="#c3d0d8"/>
        {/each}
      </svg>
      **A｜任务队列优先**

      左侧筛选候选，右侧核对证据。首页就是实际工作入口。
      <caption>结构性重设计 · 推荐</caption>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="lg" padding={2} gap={2}>
      <svg viewBox="0 0 300 205" width="100%">
        <rect width="300" height="205" rx="4" fill="#e9edf0"/>
        <rect width="29" height="205" fill="#19313e"/>
        {#each Array.from({length:8}) as _,i}
          <rect x="9" y={24+i*20} width="10" height="9" rx="2" fill="#829daa"/>
        {/each}
        <rect x="29" width="271" height="22" fill="#fff"/>
        <text x="39" y="14" fill="#304756" fontSize="7.5">今日经营 / 经营总览</text>
        {#each ["24","35","2"] as t,i}
          <rect x={36+i*87} y="29" width="82" height="28" fill="#fff" stroke="#c6d1d8"/>
          <text x={44+i*87} y="47" fontWeight="bold" fontSize="12" fill="#355063">{t}</text>
        {/each}
        <rect x="36" y="63" width="175" height="136" fill="#fff" stroke="#bac9d1"/>
        <text x="44" y="76" fontSize="8.5" fontWeight="bold" fill="#193b50">今日行动中心</text>
        {#each Array.from({length:6}) as _,i}
          <rect x="44" y={86+i*17} width={94-(i%3)*10} height="4" fill="#7894a4"/>
          <rect x="44" y={93+i*17} width="65" height="3" fill="#c2d0d8"/>
          <line x1="44" x2="203" y1={100+i*17} y2={100+i*17} stroke="#e0e6e9"/>
        {/each}
        <rect x="217" y="63" width="77" height="68" fill="#fff" stroke="#bac9d1"/>
        <text x="223" y="75" fontSize="7.5" fill="#355063">地域概览</text>
        <path d="M222 89l12 -6 12 8 -8 17 -7 -9z M253 86l15 -5 20 7 -5 9 -10 -2 -8 13 -9 -13z" fill="#b6cbd5"/>
        <text x="223" y="122" fill="#6c8390" fontSize="7">3 / 24 条</text>
        <rect x="217" y="137" width="77" height="62" fill="#fff" stroke="#bac9d1"/>
        <text x="224" y="150" fontSize="7.5" fill="#355063">证据缺口摘要</text>
        <rect x="224" y="160" width="61" height="3" fill="#a3b6c0"/>
        <rect x="224" y="172" width="41" height="3" fill="#a3b6c0"/>
      </svg>
      **B｜轻量经营总览**

      延续指标和总览结构，将地图及 Agent 降为辅助工具。
      <caption>改造范围较小</caption>
    </box>
  </grid-item>
</grid>

| 比较维度 | A 任务队列 | B 保留总览 |
|---|---|---|
| 找出优先核验对象 | 直接 | 需要进一步进入列表 |
| 资格与证据同屏 | 核心结构 | 通常需要下钻 |
| 经营全局感知 | 紧凑摘要 | 较强 |
| 注意力集中 | 强 | 中等 |
| 对原实现改动 | 较大 | 较小 |
| 与当前数据成熟度匹配 | 高 | 一般 |

**推荐 A，不推荐仅采用 B 做视觉修补。**

B 适合未来拥有大量真实执行、成本、奖励及团队数据之后的经营驾驶舱。当前 ROI 的主要任务仍是候选核验，A 更符合实际工作阶段。

---

## 04｜三个相连的核心状态

<box border radius="lg" padding={3} gap={2}>
  <row align="center">
    <box background="surface-secondary" radius="md" padding={2} flex={1}>
      <caption>01 · 发现任务</caption>
      **今日经营**
      <text size="sm">哪些候选应先核验？</text>
    </box>
    <icon name="chevron-right" color="secondary"/>
    <box background="surface-secondary" radius="md" padding={2} flex={1}>
      <caption>02 · 比较筛选</caption>
      **候选列表**
      <text size="sm">哪条记录值得深入？</text>
    </box>
    <icon name="chevron-right" color="secondary"/>
    <box background="surface-secondary" radius="md" padding={2} flex={1}>
      <caption>03 · 核对事实</caption>
      **证据详情**
      <text size="sm">证据是否充分？</text>
    </box>
  </row>
  <caption>这是页面交互状态，不是 Opportunity 或 ResearchProject 权威生命周期。</caption>
</box>

| 状态 | 主内容 | 核心交互 |
|---|---|---|
| 今日经营 | 待核验任务、临近截止、关键缺口 | 进入带筛选条件的候选列表 |
| 候选列表 | 24条候选、资格、截止日期、奖励口径 | 选择记录，右侧证据同步更新 |
| 证据详情 | 原始来源、核验时间、支持范围、未知项及阻断 | 展开来源、查看完整证据、按需打开 Agent |

候选列表默认提供临近截止与资格缺口的核验排序，而不是未经授权的机会投资排名。返回列表时保留筛选条件、选中记录、滚动位置及键盘焦点。

### 推荐文字线框

<card gap={0} padding={2}>
  <box background="#142c3a" theme="dark" padding={3} radius={{topLeft:"6px",topRight:"6px"}}>
    <row align="center">
      <icon name="hexagon" size="lg"/>
      **TOPPRISM / Research Intelligence**
      <spacer/>
      <text size="xs">候选台账 · 只读</text>
    </row>
  </box>
  <box theme="light" background="#f1f4f6" padding={2} gap={2}>
    <row align="center">
      <box flex={1} gap=1>
        <caption>今日经营 / 候选核验</caption>
        <title size="xl">待核验机会</title>
      </box>
      <box border padding={1} radius="sm">
        <row align="center" gap={1}>
          <icon name="bot" size="sm"/>
          <text size="xs">Agent</text>
        </row>
      </box>
    </row>
    <row gap={2} align="center" wrap="wrap">
      <title size="2xl" color="#243c4d" tabularNums={true}>24</title>
      <text size="sm">登记候选</text>
      <divider/>
      <text size="sm" color="#865b20">24 条资格待确认</text>
      <spacer/>
      <caption>快照 2026-12-05</caption>
    </row>
    <box background="#fff" padding={2} radius="sm" gap={1}>
      <row align="center">
        <icon name="lock" color="#956524" size="sm"/>
        <text size="sm" weight="medium">Track B：HOLD · 尚无执行授权</text>
      </row>
    </box>
    <grid columns={5} gap={2}>
      <grid-item span={3}>
        <box background="#fff" border radius="sm" padding={2} gap={2}>
          <row align="center">
            **核验队列**
            <spacer/>
            <icon name="list-filter" size="sm"/>
          </row>
          <row gap={1} wrap="wrap">
            <box border radius="sm" padding={1}><text size="xs">截止时间 <icon name="arrow-down" size="xs"/></text></box>
            <box border radius="sm" padding={1}><text size="xs">资格待确认</text></box>
          </row>
          <row background="#eef2f4" padding={1}>
            <box flex={2}><caption>候选机会</caption></box>
            <box flex={1}><caption>截止</caption></box>
          </row>
          {#each [{n:"Dis-Chem Challenge",d:"12-13",s:false},{n:"Huawei ICPC",d:"12-22",s:true},{n:"FrontierOR Challenge",d:"12-27",s:false},{n:"Vesuvius Progress Prizes",d:"12-31",s:false}] as item}
            <row background={item.s?"#e1edf5":"#ffffff"} padding={2} gap={1} align="start">
              <box flex={2} gap=1>
                <text size="sm" weight={item.s?"medium":"normal"} color="#25465a">{item.n}</text>
                <text size="xs" color="#875e28">资格待确认</text>
              </box>
              <box flex={1} gap=1>
                <text size="sm" tabularNums={true}>{item.d}</text>
                <caption>时区待核</caption>
              </box>
            </row>
            <divider color="#e5ebef"/>
          {/each}
          <caption>示意节选 · 实际显示按原台账字段绑定</caption>
        </box>
      </grid-item>
      <grid-item span={2}>
        <box background="#fff" border radius="sm" padding={2} gap={2}>
          <caption>选中记录 / O002</caption>
          <title size="lg" color="#243e51">Huawei ICPC</title>
          <badge color="warning">资格待确认</badge>
          <divider/>
          <caption>外部截止节点</caption>
          **2026-12-22**
          <text size="xs" color="#875e28">精确时间及原始时区待核验</text>
          <divider/>
          <caption>关键核验问题</caption>
          <text size="sm">参赛主体资格</text>
          <text size="sm">自动提交规则</text>
          <divider/>
          <caption>来源证据</caption>
          <row align="center">
            <icon name="file-text" size="sm" color="#326684"/>
            <box flex={1}>
              <text color="#326684" size="sm">来源记录</text>
              <caption>原文 · 核验日期</caption>
            </box>
            <icon name="chevron-right" size="xs"/>
          </row>
          <divider/>
          <caption>当前阻断</caption>
          <text size="sm">不能据此认定可参赛或可执行</text>
          <box border radius="sm" padding={2}>
            <row justify="center" align="center">
              <icon name="message-square" size="sm"/>
              <text size="xs">询问此记录 · 离线</text>
            </row>
          </box>
        </box>
      </grid-item>
    </grid>
  </box>
  <caption>方向 A 的低保真文字线框；并非渲染后的 HTML，也不是实际运行证据。</caption>
</card>

---

## 05｜视觉设计规范

设计语言定位为**专业研究工作台，而非通用 SaaS 卡片仪表盘**。保留此前偏好的低饱和、多层信息结构，但不以装饰性立体效果牺牲阅读效率。

<grid columns={2} gap={3}>
  <grid-item>
    <box gap={2}>
      **配色**

      {#each [{c:"#132D3B",t:"导航 / 深墨蓝"},{c:"#F3F5F7",t:"工作区背景"},{c:"#FFFFFF",t:"证据工作面"},{c:"#253746",t:"正文主色"},{c:"#28658A",t:"选中 / 可交互"},{c:"#94621F",t:"未知 / 待核验"},{c:"#A33236",t:"失败 / 明确阻断"}] as item}
        <row align="center">
          <box size="25px" radius="sm" background={item.c} border/>
          <box flex={1}>
            <text size="sm">{item.t}</text>
            <caption>{item.c}</caption>
          </box>
        </row>
      {/each}
    </box>
  </grid-item>
  <grid-item>
    <box gap={2}>
      **中文排版**
      <box border radius="md" padding={3} gap={2}>
        <text size="xs" color="secondary">24–28px / 页面标题</text>
        <title size="2xl">候选机会核验</title>
        <divider/>
        <caption>16–18px / 区域标题</caption>
        <title size="md">规则与资格证据</title>
        <divider/>
        <caption>13–14px / 正文与表格</caption>
        待确认参赛主体资格
        <divider/>
        <caption>12px / 最小关键信息字号</caption>
        <text size="xs">来源日期 · 原始时区未知</text>
      </box>
    </box>
  </grid-item>
</grid>

| 设计要素 | 拟定规范 |
|---|---|
| 字体 | PingFang SC / Noto Sans SC / 系统无衬线回退；数字采用等宽数字 |
| 页面层级 | 深色导航、浅灰工作区、白色内容面、细线分隔 |
| 间距 | 4 / 8 / 12 / 16 / 24 / 32px |
| 表格密度 | 常规行高48–52px，两行信息采用56px；冻结表头 |
| 圆角 | 4–6px，避免大圆角卡片墙 |
| 图标 | 仅用于导航、筛选、来源、状态及明确动作 |
| 日期 | 统一日期格式，时区及精确时间不得推测 |
| Agent | 默认关闭；记录绑定，离线限制常驻显示 |
| 图表 | 只在具有真实分析任务时使用，不添加装饰性图表 |

以上尺寸和色彩是本项目拟议设计参数，并非已经通过 AI-NIE 门禁的实测值。

### 响应式断点

| 视口宽度 | 页面布局 |
|---|---|
| ≥1440px | 184–200px导航 + 弹性候选表 + 380–440px证据面板 |
| 1200–1439px | 紧凑导航 + 双栏工作区，保留关键证据同屏 |
| 1024–1199px | 图标导航；记录证据采用可展开区域 |
| 768–1023px | 列表与详情切换，关键证据摘要固定显示 |
| ≤767px | 单列阅读，记录标题、资格、截止及阻断置顶 |

狭窄视口不能通过隐藏资格或截止时间来实现“无溢出”。必须重排关键字段，复杂表格只允许局部受控滚动。

## 06｜空态、未知与 HOLD 的表现

<grid columns={2} gap={2}>
  <grid-item>
    <box border radius="md" padding={3} gap={2}>
      <icon name="search-x" color="secondary" size="xl"/>
      **没有符合筛选条件的记录**
      <text size="sm" color="secondary">调整资格或截止时间筛选，当前候选台账未被修改。</text>
      <text size="sm" color="#326b91">清除筛选条件</text>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="md" padding={3} gap={2}>
      <icon name="database" color="secondary" size="xl"/>
      **数据尚未接入**
      <text size="sm" color="secondary">当前无法计算实际成本及经营收益，不代表收益为零。</text>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="md" padding={3} gap={2}>
      <icon name="file-question" color="#94621f" size="xl"/>
      **证据不足**
      <text size="sm">截止时区未核验，不能计算精确剩余时间。</text>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="md" padding={3} gap={2}>
      <icon name="lock" color="#94621f" size="xl"/>
      **HOLD · 执行受阻**
      <text size="sm">未取得执行授权。可查看记录与现有证据，不可报名或提交。</text>
    </box>
  </grid-item>
</grid>

四种状态必须明确区分，不能统一显示为“暂无数据”，更不能使用绿色成功标记暗示已具备参赛资格。

---

## 07｜AI-NIE MUST / SHOULD 清单及取证计划

下面是本轮建议提交所有者确认的项目级设计约束。尚未经过 AI-NIE 规则库检索及确定性编译，不冒充仓库中已注册的规则 ID。

{@body const checks=[["M01","首屏任务队列优先","1535×990及1440×900前后实际截图"],["M02","资格、截止、时区、来源与阻断同屏","DOM容器绑定及截图几何检查"],["M03","候选与DEMO隔离，HOLD保持","负向动作、数据隔离与状态检查"],["M04","Agent默认关闭，绑定当前记录","切换记录后的上下文检查"],["M05","键盘可完成筛选、选中、下钻及返回","Tab / Enter / Esc与焦点恢复记录"],["M06","正常文字对比度≥4.5:1，大字≥3:1","实际渲染前景与背景色检测"],["M07","所有指定视口无页面横向溢出","scrollWidth、可见区域及裁切检查"],["M08","空态、未知、未接入及HOLD语义独立","四类状态实际截图"],["M09","冻结工件及业务数据不变","修改前后文件摘要及业务数据比较"],["S01","减少等权卡片和重复信息","首屏前后对照"],["S02","常规表格行高48–52px","实际行高与阅读密度检查"],["S03","地图迁至市场洞察并标明覆盖分母","地图页截图及3/24口径核对"],["S04","统一中文排版、间距、令牌和图标","CSS令牌引用审计"],["S05","降低任务路径切换次数","固定任务轨迹前后比较"]]}
<card gap={2}>
  <row align="center">
    **设计专项验收清单**
    <spacer/>
    <caption>全部 NOT_RUN</caption>
  </row>
  {#each checks as c,i}
    {#if i===0 || i===9}
      <box background="surface-secondary" padding={2} radius="sm">
        **{i===0?"MUST · 生成前硬约束":"SHOULD · 生成后精修目标"}**
      </box>
    {/if}
    <row align="start">
      <icon name="square" color="secondary" size="sm"/>
      <box flex={1} gap=1>
        <text size="sm" weight="medium">{c[0]} · {c[1]}</text>
        <caption>取证：{c[2]}</caption>
      </box>
    </row>
  {/each}
</card>

### 实际取证矩阵

选定方向后，应使用同一浏览器、同一数据快照、相同缩放比例及字体环境，先捕获未经修改的第三轮原型，再捕获独立设计副本。

| 验收场景 | 取证要求 |
|---|---|
| 今日经营 | 原页面与新页面同视口截图 |
| 候选列表 | 同筛选、同排序、同记录集截图 |
| 单条证据详情 | 同一候选的完整证据截图 |
| Agent 展开 | 绑定记录、上下文及离线说明 |
| 键盘操作 | 实际键盘轨迹、焦点环及返回焦点 |
| 狭窄视口 | 1280×720、1024×768、834×1194、390×844 |
| 空态及 HOLD | 实际触发状态，不使用静态假截图 |
| 对比度与几何 | 元素级原始检测结果、失败项与截图对应 |

每份证据须绑定原型摘要、测试命令、浏览器环境、视口、预期结果及实际观察。设计美观程度另行评审，不用浏览器无报错替代视觉质量。

## 08｜AI-NIE 三项技能的实施边界

| AI-NIE 技能 | 本轮使用情况 | 选定方向后的职责 |
|---|---|---|
| `ainie-spec` | 已读取原始技能，应用任务、证据同屏与MUST/SHOULD设计原则；CLI未运行 | 编译 GovernanceFacts、TaskContract、四层 InteractionSpec |
| `ainie-proto` | NOT_RUN | 基于通过门禁的规格生成独立设计副本，不覆盖R12 |
| `ainie-audit` | NOT_RUN | 执行静态、运行时、几何、对比度、注意力及交互检查 |

其中 `ainie-spec` 要求的治理裁决、R5 模式检索、契约验证，以及 README 所述9项 MUST 注意力探针和外部盲评，均未实际运行，状态全部为 **NOT_RUN**。

本轮实际取得的是仓库规范、历史页面视觉证据和设计提案，不是机器编译后的 InteractionSpec，也没有生成任何 ROI 设计验收分数。

---

## 09｜请确认设计方向

{@body const [direction,setDirection]=DIL.useState("A")}
<card gap={3}>
  <radio-group direction="col" value={direction} onChange={setDirection}>
    <radio value="A">
      **A｜候选机会核验工作台**
      <caption>任务优先、列表与证据同屏、Agent按需调用。</caption>
    </radio>
    <radio value="B">
      **B｜经营总览精修**
      <caption>保留整体结构，降低地图和Agent的视觉权重。</caption>
    </radio>
  </radio-group>
  <divider/>
  <button block onClick={()=>GenUI.issueNewTurn("选择设计方向 "+direction+"。下一步仅开展 AI-NIE 设计规格及取证工作，使用独立设计副本，不覆盖冻结原型及 MANIFEST，不改变业务数据、权限和 HOLD。")}>确认设计方向 {direction}</button>
</card>

**我的建议是选 A。** 将 ROI 的高级感建立在任务聚焦、信息密度、清晰的证据关系与稳定的交互结构上，而不是依赖更多卡片、更大的地图或者更复杂的视觉装饰。

本轮没有修改冻结原型、MANIFEST、业务数据及权限，没有实施成品改造，正式实施交接及 Track B 的 HOLD 保持不变。
