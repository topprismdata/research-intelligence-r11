# ROI R01–R12 第4轮开发者自审（J1 / J2 / J8）

性质：开发者自述，不是独立证据。仅自审，不修改第3轮及原始工件，不裁决 J3/J4/J5/J6/J7/J9。MATCH 等为指定对账分类，不是 D12 状态。历史执行真实性不因转录一致而获验证。

## J1 全70条

命令实际执行：在本报告伴随目录执行 `python j1_audit.py /tmp/roi4 .`。`/tmp/roi4/r1,r2,r3` 为各轮包解压目录；`orig11` 为补交 R11 原包，`orig10` 为其中嵌套 R10 包。J1_observations.json 逐项保留实际断言表达式、输出及缺失理由。所有70条 actual 与原 JSON 对象相等，原始文件摘要匹配；当前工件限定对账 49 MATCH、5 MISMATCH、16 UNVERIFIABLE，证据状态 INCONCLUSIVE。MATCH 不声称历史行为或完整当前行为通过。

```tsv
test_id	verdict	evidence_locator	command_used	note
ROI-R10-LOCAL-01	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/0/actual; orig10/ROI_R10_Browser_Checks.json#/checks/0; J1_observations.json#/ROI-R10-LOCAL-01	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-02	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/1/actual; orig10/ROI_R10_Browser_Checks.json#/checks/1; J1_observations.json#/ROI-R10-LOCAL-02	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-03	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/2/actual; orig10/ROI_R10_Browser_Checks.json#/checks/2; J1_observations.json#/ROI-R10-LOCAL-03	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-04	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/3/actual; orig10/ROI_R10_Browser_Checks.json#/checks/3; J1_observations.json#/ROI-R10-LOCAL-04	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-05	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/4/actual; orig10/ROI_R10_Browser_Checks.json#/checks/4; J1_observations.json#/ROI-R10-LOCAL-05	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-06	UNVERIFIABLE	r3/review/ROI_R10_Browser_Checks.json#/checks/5/actual; orig10/ROI_R10_Browser_Checks.json#/checks/5; J1_observations.json#/ROI-R10-LOCAL-06	python j1_audit.py /tmp/roi4 .	历史地图点/目标ID未指定；HTML L51 有多个图层与下钻，无法确定原断言
ROI-R10-LOCAL-07	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/6/actual; orig10/ROI_R10_Browser_Checks.json#/checks/6; J1_observations.json#/ROI-R10-LOCAL-07	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-08	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/7/actual; orig10/ROI_R10_Browser_Checks.json#/checks/7; J1_observations.json#/ROI-R10-LOCAL-08	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-09	UNVERIFIABLE	r3/review/ROI_R10_Browser_Checks.json#/checks/8/actual; orig10/ROI_R10_Browser_Checks.json#/checks/8; J1_observations.json#/ROI-R10-LOCAL-09	python j1_audit.py /tmp/roi4 .	首页容量同步历史预期值、点击序列未保存；HTML L55-60
ROI-R10-LOCAL-10	UNVERIFIABLE	r3/review/ROI_R10_Browser_Checks.json#/checks/9/actual; orig10/ROI_R10_Browser_Checks.json#/checks/9; J1_observations.json#/ROI-R10-LOCAL-10	python j1_audit.py /tmp/roi4 .	方案同步历史预期及操作序列未保存；HTML L55-67
ROI-R10-LOCAL-11	MISMATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/10/actual; orig10/ROI_R10_Browser_Checks.json#/checks/10; J1_observations.json#/ROI-R10-LOCAL-11	python j1_audit.py /tmp/roi4 .	现为HOLD，receipt=null，批准按钮不出现；第2轮有意撤回旧演练路径；保留历史，不改工件
ROI-R10-LOCAL-12	UNVERIFIABLE	r3/review/ROI_R10_Browser_Checks.json#/checks/11/actual; orig10/ROI_R10_Browser_Checks.json#/checks/11; J1_observations.json#/ROI-R10-LOCAL-12	python j1_audit.py /tmp/roi4 .	当前拒绝执行但因UNKNOWN先行HOLD，旧STALE路径未触发；原测试断言未保存；不可宣称原机制重现
ROI-R10-LOCAL-13	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/12/actual; orig10/ROI_R10_Browser_Checks.json#/checks/12; J1_observations.json#/ROI-R10-LOCAL-13	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-14	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/13/actual; orig10/ROI_R10_Browser_Checks.json#/checks/13; J1_observations.json#/ROI-R10-LOCAL-14	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-15	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/14/actual; orig10/ROI_R10_Browser_Checks.json#/checks/14; J1_observations.json#/ROI-R10-LOCAL-15	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-16	UNVERIFIABLE	r3/review/ROI_R10_Browser_Checks.json#/checks/15/actual; orig10/ROI_R10_Browser_Checks.json#/checks/15; J1_observations.json#/ROI-R10-LOCAL-16	python j1_audit.py /tmp/roi4 .	real mode isolation 未给出检查对象及边界；HTML L74,L80 仅可定位模式分支
ROI-R10-LOCAL-17	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/16/actual; orig10/ROI_R10_Browser_Checks.json#/checks/16; J1_observations.json#/ROI-R10-LOCAL-17	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-18	UNVERIFIABLE	r3/review/ROI_R10_Browser_Checks.json#/checks/17/actual; orig10/ROI_R10_Browser_Checks.json#/checks/17; J1_observations.json#/ROI-R10-LOCAL-18	python j1_audit.py /tmp/roi4 .	原记录 errors=[]，没有观测区间、完整日志及入口绑定；不能复原历史无 pageerror
ROI-R10-LOCAL-19	UNVERIFIABLE	r3/review/ROI_R10_Browser_Checks.json#/checks/18/actual; orig10/ROI_R10_Browser_Checks.json#/checks/18; J1_observations.json#/ROI-R10-LOCAL-19	python j1_audit.py /tmp/roi4 .	历史 file:// 策略错误原文忠实；环境及当次入口未绑定，当前未重跑 file://
ROI-R10-LOCAL-20	MISMATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/19/actual; orig10/ROI_R10_Browser_Checks.json#/checks/19; J1_observations.json#/ROI-R10-LOCAL-20	python j1_audit.py /tmp/roi4 .	现为HOLD，receipt=null，批准按钮不出现；第2轮有意撤回旧演练路径；保留历史，不改工件
ROI-R10-LOCAL-21	MATCH	r3/review/ROI_R10_Browser_Checks.json#/checks/20/actual; orig10/ROI_R10_Browser_Checks.json#/checks/20; J1_observations.json#/ROI-R10-LOCAL-21	python j1_audit.py /tmp/roi4 .	
ROI-R10-LOCAL-22	UNVERIFIABLE	r3/review/ROI_R10_Browser_Checks.json#/checks/21/actual; orig10/ROI_R10_Browser_Checks.json#/checks/21; J1_observations.json#/ROI-R10-LOCAL-22	python j1_audit.py /tmp/roi4 .	real route smoke 未列路由、检查条件及日志；不能以路由存在证明原测试
ROI-R10-LOCAL-23	UNVERIFIABLE	r3/review/ROI_R10_Browser_Checks.json#/checks/22/actual; orig10/ROI_R10_Browser_Checks.json#/checks/22; J1_observations.json#/ROI-R10-LOCAL-23	python j1_audit.py /tmp/roi4 .	demo route smoke 未列路由、检查条件及日志；不能以路由存在证明原测试
ROI-R10-LOCAL-24	UNVERIFIABLE	r3/review/ROI_R10_Browser_Checks.json#/checks/23/actual; orig10/ROI_R10_Browser_Checks.json#/checks/23; J1_observations.json#/ROI-R10-LOCAL-24	python j1_audit.py /tmp/roi4 .	历史 no UI page errors 无观测区间及日志；不能重证
ROI-R11-LOCAL-01	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/0/actual; orig11/ROI_R11_Browser_Checks.json#/checks/0; J1_observations.json#/ROI-R11-LOCAL-01	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-02	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/1/actual; orig11/ROI_R11_Browser_Checks.json#/checks/1; J1_observations.json#/ROI-R11-LOCAL-02	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-03	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/2/actual; orig11/ROI_R11_Browser_Checks.json#/checks/2; J1_observations.json#/ROI-R11-LOCAL-03	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-04	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/3/actual; orig11/ROI_R11_Browser_Checks.json#/checks/3; J1_observations.json#/ROI-R11-LOCAL-04	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-05	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/4/actual; orig11/ROI_R11_Browser_Checks.json#/checks/4; J1_observations.json#/ROI-R11-LOCAL-05	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-06	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/5/actual; orig11/ROI_R11_Browser_Checks.json#/checks/5; J1_observations.json#/ROI-R11-LOCAL-06	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-07	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/6/actual; orig11/ROI_R11_Browser_Checks.json#/checks/6; J1_observations.json#/ROI-R11-LOCAL-07	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-08	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/7/actual; orig11/ROI_R11_Browser_Checks.json#/checks/7; J1_observations.json#/ROI-R11-LOCAL-08	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-09	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/8/actual; orig11/ROI_R11_Browser_Checks.json#/checks/8; J1_observations.json#/ROI-R11-LOCAL-09	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-10	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/9/actual; orig11/ROI_R11_Browser_Checks.json#/checks/9; J1_observations.json#/ROI-R11-LOCAL-10	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-11	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/10/actual; orig11/ROI_R11_Browser_Checks.json#/checks/10; J1_observations.json#/ROI-R11-LOCAL-11	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-12	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/11/actual; orig11/ROI_R11_Browser_Checks.json#/checks/11; J1_observations.json#/ROI-R11-LOCAL-12	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-13	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/12/actual; orig11/ROI_R11_Browser_Checks.json#/checks/12; J1_observations.json#/ROI-R11-LOCAL-13	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-14	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/13/actual; orig11/ROI_R11_Browser_Checks.json#/checks/13; J1_observations.json#/ROI-R11-LOCAL-14	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-15	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/14/actual; orig11/ROI_R11_Browser_Checks.json#/checks/14; J1_observations.json#/ROI-R11-LOCAL-15	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-16	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/15/actual; orig11/ROI_R11_Browser_Checks.json#/checks/15; J1_observations.json#/ROI-R11-LOCAL-16	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-17	UNVERIFIABLE	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/16/actual; orig11/ROI_R11_Browser_Checks.json#/checks/16; J1_observations.json#/ROI-R11-LOCAL-17	python j1_audit.py /tmp/roi4 .	R10 capacity sync regression 未列确切入口、初值、期望及日志；HTML L55-67
ROI-R11-LOCAL-18	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/17/actual; orig11/ROI_R11_Browser_Checks.json#/checks/17; J1_observations.json#/ROI-R11-LOCAL-18	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-19	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/18/actual; orig11/ROI_R11_Browser_Checks.json#/checks/18; J1_observations.json#/ROI-R11-LOCAL-19	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-20	MATCH	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/19/actual; orig11/ROI_R11_Browser_Checks.json#/checks/19; J1_observations.json#/ROI-R11-LOCAL-20	python j1_audit.py /tmp/roi4 .	
ROI-R11-LOCAL-21	UNVERIFIABLE	r3/ROI_R11_package/ROI_R11_Browser_Checks.json#/checks/20/actual; orig11/ROI_R11_Browser_Checks.json#/checks/20; J1_observations.json#/ROI-R11-LOCAL-21	python j1_audit.py /tmp/roi4 .	原 errors=[]；无历史浏览器原始日志、观测范围
ROI-R12-LOCAL-01	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/0/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/0; J1_observations.json#/ROI-R12-LOCAL-01	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-02	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/1/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/1; J1_observations.json#/ROI-R12-LOCAL-02	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-03	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/2/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/2; J1_observations.json#/ROI-R12-LOCAL-03	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-04	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/3/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/3; J1_observations.json#/ROI-R12-LOCAL-04	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-05	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/4/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/4; J1_observations.json#/ROI-R12-LOCAL-05	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-06	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/5/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/5; J1_observations.json#/ROI-R12-LOCAL-06	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-07	MISMATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/6/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/6; J1_observations.json#/ROI-R12-LOCAL-07	python j1_audit.py /tmp/roi4 .	第2轮有意撤回奖金聚合/下钻；历史PASS与当前撤销状态不符；保留历史，不改工件
ROI-R12-LOCAL-08	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/7/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/7; J1_observations.json#/ROI-R12-LOCAL-08	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-09	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/8/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/8; J1_observations.json#/ROI-R12-LOCAL-09	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-10	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/9/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/9; J1_observations.json#/ROI-R12-LOCAL-10	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-11	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/10/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/10; J1_observations.json#/ROI-R12-LOCAL-11	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-12	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/11/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/11; J1_observations.json#/ROI-R12-LOCAL-12	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-13	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/12/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/12; J1_observations.json#/ROI-R12-LOCAL-13	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-14	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/13/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/13; J1_observations.json#/ROI-R12-LOCAL-14	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-15	MISMATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/14/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/14; J1_observations.json#/ROI-R12-LOCAL-15	python j1_audit.py /tmp/roi4 .	第2轮有意撤回奖金聚合/下钻；历史PASS与当前撤销状态不符；保留历史，不改工件
ROI-R12-LOCAL-16	MISMATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/15/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/15; J1_observations.json#/ROI-R12-LOCAL-16	python j1_audit.py /tmp/roi4 .	第2轮有意撤回奖金聚合/下钻；历史PASS与当前撤销状态不符；保留历史，不改工件
ROI-R12-LOCAL-17	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/16/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/16; J1_observations.json#/ROI-R12-LOCAL-17	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-18	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/17/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/17; J1_observations.json#/ROI-R12-LOCAL-18	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-19	UNVERIFIABLE	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/18/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/18; J1_observations.json#/ROI-R12-LOCAL-19	python j1_audit.py /tmp/roi4 .	仅O016节点/证据渲染实测，历史“完整”未给出覆盖对象范围；需原断言
ROI-R12-LOCAL-20	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/19/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/19; J1_observations.json#/ROI-R12-LOCAL-20	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-21	UNVERIFIABLE	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/20/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/20; J1_observations.json#/ROI-R12-LOCAL-21	python j1_audit.py /tmp/roi4 .	当前只重测同查询计数24；原称“数据缺口”未定义具体缺口/入口，需原断言
ROI-R12-LOCAL-22	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/21/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/21; J1_observations.json#/ROI-R12-LOCAL-22	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-23	MATCH	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/22/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/22; J1_observations.json#/ROI-R12-LOCAL-23	python j1_audit.py /tmp/roi4 .	
ROI-R12-LOCAL-24	UNVERIFIABLE	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/23/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/23; J1_observations.json#/ROI-R12-LOCAL-24	python j1_audit.py /tmp/roi4 .	13个工作视图未列路由和每个渲染断言；不能复原冒烟范围
ROI-R12-LOCAL-25	UNVERIFIABLE	r3/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/24/actual; r1/ROI_R12_package/ROI_R12_Browser_Checks.json#/checks/24; J1_observations.json#/ROI-R12-LOCAL-25	python j1_audit.py /tmp/roi4 .	原 page_errors=[]；无历史观测区间与原始日志
```

### 历史执行绑定

原 R10 `orig10/ROI_R10_Change_and_Acceptance.md:25-28`：Playwright/Chromium 1536×1024 set_content；沙盒→比较→生成改期提案→批准→应用，其他为JS探针；file:// 被 ERR_BLOCKED_BY_ADMINISTRATOR 拒绝。原 R11 `orig11/ROI_R11_Change_and_Acceptance.md:23-26`：同类环境，21项UI与状态探针，未重试file://。原 R12 `r1/ROI_R12_package/ROI_R12_Change_and_Acceptance.md:26-27`：10静态、15浏览器检查，Chromium set_content。均未留存可追溯的历史执行者身份、精确脚本/命令、逐项退出码、WP绑定、逐项时间及原始运行日志；在当前证据范围不可追溯，不能从报告反造命令。R3探针脚本另外找到，但不是R10/11/12原始检查脚本。

69项 PASS_REPORTED 和1项 INCONCLUSIVE 是历史申报状态；70项 current_revision_status=NOT_RUN 是这些历史证据对当前修订版的状态。两者并存正确，不能将历史申报用于当前有效验收。本轮窄范围自测另记，不覆盖历史字段。

### 观察范围与措辞审查

定位：每项见 J1.tsv 对应 test_id、J1_transcription.json actual 及 J1_observations.json；命令同上。因历史原始日志未存，不能断言当时实际上观察了什么，以下为明确超范围风险而非指控伪造：

| test_id（ROI- 前缀省略） | 断言及边界 |
|---|---|
| R10-LOCAL-18、24；R11-LOCAL-21 | no page errors/no UI page errors/no page error 只能解释为所运行探针未观察到，不能解释为全页面无错误。 |
| R12-LOCAL-25 | 原文“未观察运行异常”措辞适当，仍缺历史观察范围。 |
| R12-LOCAL-05 | 无伪造项目/成本：只能证明检查到字段为空，不能证明全部数据真实性。 |
| R12-LOCAL-08 | 新增有证据和节点：对象存在不等于证据内容或外部事实核验。 |
| R12-LOCAL-10 | 独立JSON指单独文件，不是独立来源或独立评审。 |
| R11-LOCAL-11 | independent candidates 仅为两个合成状态对象隔离，不是科研/评审独立性。 |
| R12-LOCAL-19 | 完整节点及证据：未定义完整范围，当前只复查O016，不能推广。 |
| R12-LOCAL-07、15、16 | 算术/图层/下钻观察不能证明有效奖励池；该口径已撤销。 |
| R10-LOCAL-06、09、10、16；R11-LOCAL-17；R12-LOCAL-21 | 原目标、同步范围或隔离边界未完整记录；不能宣称覆盖全部对象。 |
| R10-LOCAL-22、23；R12-LOCAL-24 | 路由冒烟不等于功能覆盖；实际路由集未存。 |
| R12-LOCAL-03；R11-LOCAL-12至16 | 数据保留及模拟行为不能外推生产执行、授权或安全。 |

5个MISMATCH均是已主动更改的功能：R10-11/20旧批准回执路径、R12-07/15/16旧奖金统计路径。不应将当前工件改回去；若获后续文档修订授权，应加明确历史限定。16个UNVERIFIABLE逐条理由在表中，不补造历史证据。

## J2 整改逐项对账

实际执行 `python j2_audit.py /tmp/roi4 .`。以下为57个语义对账项（53 YES、4 PARTIAL），另附94个差异块的完整对账，避免遗漏技术性变更。报告短引用按原报告词句抽取，部分为短片段。仅说明字节与回写情况，不裁决IA-T17降级合法性或关闭项状态。

```tsv
change_id	file	claimed_effect	present_in_round3_bytes	evidence_locator	note
R2-01	ROI_R12_package/ROI_R12_Snapshot.json	撤回奖金头条	YES	#/nominal_cash_subset; #/cash_subset_ids; #/cash_subset_status; #/cash_subset_scope	
R2-02	ROI_R12_package/ROI_R12_Market_Evidence.json	撤回派生严格资格标记	YES	#/summary; #/new_opportunities/0..8	
R2-03	ROI_R12_package/ROI_R12_Opportunity_Registry.json	保留逐条原始奖励事实	YES	#/opportunities/0..23 excluding only retraction fields	
R2-04	ROI_R12_package/Research_Intelligence_R12_Prototype.html	HTML 驾驶舱/地图/趋势	YES	ROI_R12_package/Research_Intelligence_R12_Prototype.html:L6; ROI_R12_package/Research_Intelligence_R12_Prototype.html:L129; ROI_R12_package/Research_Intelligence_R12_Prototype.html:L132; ROI_R12_package/Research_Intelligence_R12_Prototype.html:L137	
R2-05	ROI_R12_package/ROI_R12_Change_and_Acceptance.md	撤回奖金头条	YES	ROI_R12_package/ROI_R12_Change_and_Acceptance.md:L16	
R2-C10	review/ROI_R10_Browser_Checks.json	每条17字段，独立复核者 UNASSIGNED	YES	#/checks/0..23	字段存在不等于事实齐备；历史运行绑定未知
R2-V10	ROI_design_docs/ROI_R10_Change_and_Acceptance.md	项目裁决（评审意见，非执行授权）	YES	ROI_design_docs/ROI_R10_Change_and_Acceptance.md:L37; ROI_design_docs/ROI_R10_Change_and_Acceptance.md:L42	
R3-C11	ROI_R11_package/ROI_R11_Browser_Checks.json	每条17字段，独立复核者 UNASSIGNED	YES	#/checks/0..20	字段存在不等于事实齐备；历史运行绑定未知
R3-V11	ROI_R11_package/ROI_R11_Change_and_Acceptance.md	项目裁决（评审意见，非执行授权）	YES	ROI_R11_package/ROI_R11_Change_and_Acceptance.md:L33; ROI_R11_package/ROI_R11_Change_and_Acceptance.md:L38	
R2-C12	ROI_R12_package/ROI_R12_Browser_Checks.json	每条17字段，独立复核者 UNASSIGNED	PARTIAL	#/checks/0..24	17字段及状态正确；raw_artifact 路径指向改写后JSON，sha却是原始JSON，需明确指向原始证据ZIP!路径（本轮不修）
R2-V12	ROI_R12_package/ROI_R12_Change_and_Acceptance.md	项目裁决（评审意见，非执行授权）	YES	ROI_R12_package/ROI_R12_Change_and_Acceptance.md:L38; ROI_R12_package/ROI_R12_Change_and_Acceptance.md:L43	
R3-L11a	ROI_R11_package/Research_Intelligence_R11_Prototype.html	分支表、按钮及事件详情仍使用裸名。本轮三者统一	YES	ROI_R11_package/Research_Intelligence_R11_Prototype.html:L92; ROI_R11_package/Research_Intelligence_R11_Prototype.html:L95; ROI_R11_package/Research_Intelligence_R11_Prototype.html:L100	
R3-L11b	ROI_R11_package/Research_Intelligence_R11_Prototype.html	退出终态不可继续推进	YES	ROI_R11_package/Research_Intelligence_R11_Prototype.html:L99; ROI_R11_package/Research_Intelligence_R11_Prototype.html:L106; J8 j8_results.json (10 rows per version)	
R3-L11c	ROI_R11_package/Research_Intelligence_R11_Prototype.html	非 D07 权威迁移，不构成 D08 职责分离验证	YES	ROI_R11_package/Research_Intelligence_R11_Prototype.html:L106; ROI_R11_package/Research_Intelligence_R11_Prototype.html:L107	
R3-L12a	ROI_R12_package/Research_Intelligence_R12_Prototype.html	分支表、按钮及事件详情仍使用裸名。本轮三者统一	YES	ROI_R12_package/Research_Intelligence_R12_Prototype.html:L92; ROI_R12_package/Research_Intelligence_R12_Prototype.html:L95; ROI_R12_package/Research_Intelligence_R12_Prototype.html:L100	
R3-L12b	ROI_R12_package/Research_Intelligence_R12_Prototype.html	退出终态不可继续推进	YES	ROI_R12_package/Research_Intelligence_R12_Prototype.html:L99; ROI_R12_package/Research_Intelligence_R12_Prototype.html:L106; J8 j8_results.json (10 rows per version)	
R3-L12c	ROI_R12_package/Research_Intelligence_R12_Prototype.html	非 D07 权威迁移，不构成 D08 职责分离验证	YES	ROI_R12_package/Research_Intelligence_R12_Prototype.html:L106; ROI_R12_package/Research_Intelligence_R12_Prototype.html:L107	
R2-P10a	ROI_design_docs/Research_Intelligence_R10_Prototype.html	status:HOLD,required_authorization:UNKNOWN,expiry:UNKNOWN	YES	ROI_design_docs/Research_Intelligence_R10_Prototype.html:L68	
R2-P10b	ROI_design_docs/Research_Intelligence_R10_Prototype.html	原批准/应用入口增加 UNKNOWN 拒绝条件	YES	ROI_design_docs/Research_Intelligence_R10_Prototype.html:L69; ROI_design_docs/Research_Intelligence_R10_Prototype.html:L70	
R2-P10c	ROI_design_docs/Research_Intelligence_R10_Prototype.html	UI 显示 R08 缺失字段及 UNKNOWN	YES	ROI_design_docs/Research_Intelligence_R10_Prototype.html:L71	
R3-P11a	ROI_R11_package/Research_Intelligence_R11_Prototype.html	status:HOLD,required_authorization:UNKNOWN,expiry:UNKNOWN	YES	ROI_R11_package/Research_Intelligence_R11_Prototype.html:L68	
R3-P11b	ROI_R11_package/Research_Intelligence_R11_Prototype.html	原批准/应用入口增加 UNKNOWN 拒绝条件	YES	ROI_R11_package/Research_Intelligence_R11_Prototype.html:L69; ROI_R11_package/Research_Intelligence_R11_Prototype.html:L70	
R3-P11c	ROI_R11_package/Research_Intelligence_R11_Prototype.html	UI 显示 R08 缺失字段及 UNKNOWN	YES	ROI_R11_package/Research_Intelligence_R11_Prototype.html:L71	
R2-P12a	ROI_R12_package/Research_Intelligence_R12_Prototype.html	status:HOLD,required_authorization:UNKNOWN,expiry:UNKNOWN	YES	ROI_R12_package/Research_Intelligence_R12_Prototype.html:L68	
R2-P12b	ROI_R12_package/Research_Intelligence_R12_Prototype.html	原批准/应用入口增加 UNKNOWN 拒绝条件	YES	ROI_R12_package/Research_Intelligence_R12_Prototype.html:L69; ROI_R12_package/Research_Intelligence_R12_Prototype.html:L70	
R2-P12c	ROI_R12_package/Research_Intelligence_R12_Prototype.html	UI 显示 R08 缺失字段及 UNKNOWN	YES	ROI_R12_package/Research_Intelligence_R12_Prototype.html:L71	
R2-04R	review/round3_rectification_report.md	修正图示（教学投影，非 D07 权威迁移	YES	review/round3_rectification_report.md:L20-29	
R3-02A	review/original_R11_Review_Package.zip	原包以原始字节存于 review/original_R11_Review_Package.zip	YES	SHA-256; current archive bytes == supplied archive	
R3-02B	ROI_R11_package/Research_Intelligence_R11_Prototype.html	未修改其内嵌知识、机会等数据	YES	ROI_R11_package/Research_Intelligence_R11_Prototype.html:L6; ROI_R11_package/Research_Intelligence_R11_Prototype.html:L84	
R3-A1	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	原始快照/决策文件存在声明撤回	YES	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md:L7; ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md:L140	
R3-A2	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	三个数不宣称为已核验指标	YES	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md:L73	
R3-A3	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	第7/138行及首屏声明逐字修改	YES	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md:L7; ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md:L140	
R3-B	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	单文件离线原型范围 NOT_APPLICABLE，替代验收	YES	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md:L136	仅核对条款存在，不裁决降级合法性（J6）
R3-C1	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	28业务视图+IA29全局搜索工具。P0=19	YES	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md:L24; IA01–IA29 table L28-56; ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md:L108	
R3-C2	ROI_design_docs/ROI_Web_Agent_Integration_Design_v0.1.md	R08/R09原文引用已纠正	YES	ROI_design_docs/ROI_Web_Agent_Integration_Design_v0.1.md:L58	
R3-C3	ROI_design_docs/ROI_R09_Product_Review.md	R08/R09原文引用已纠正	YES	ROI_design_docs/ROI_R09_Product_Review.md:L6	
R3-C10	ROI_design_docs/ROI_R10_Change_and_Acceptance.md	R10/R11/R12验收附记统一分母	YES	ROI_design_docs/ROI_R10_Change_and_Acceptance.md:L46	
R3-C11	ROI_R11_package/ROI_R11_Change_and_Acceptance.md	R10/R11/R12验收附记统一分母	YES	ROI_R11_package/ROI_R11_Change_and_Acceptance.md:L43	
R3-C12	ROI_R12_package/ROI_R12_Change_and_Acceptance.md	R10/R11/R12验收附记统一分母	YES	ROI_R12_package/ROI_R12_Change_and_Acceptance.md:L47	
R3-06	review/ROI_R10_Browser_Checks.json	R10 检查记录归位	YES	#/checks/0..23/raw_artifact; original nested R10 JSON sha256	
R3-T	TRS_v0.9.0-rc2/	原始R11、TRS和历史截图字节不变	YES	21 files including MANIFEST; 20 payload files; byte compare against r1	
R2-S1	review/historical_R12_previews/ROI_R12_Calendar_Preview.png	五张旧截图移至 review/historical_R12_previews，字节不变	YES	SHA-256 f1645a000a7c9250e7dc066da02354e7f94937985111c93c7f9835a1abc655fd	
R2-S2	review/historical_R12_previews/ROI_R12_Changes_Preview.png	五张旧截图移至 review/historical_R12_previews，字节不变	YES	SHA-256 256753b464ac6815d513342123094f196987e68d12964c675ad214ffaeca1da1	
R2-S3	review/historical_R12_previews/ROI_R12_Map_Preview.png	五张旧截图移至 review/historical_R12_previews，字节不变	YES	SHA-256 3492a57f3dc7f15850c11348c45016bb8bdefae98fd90f1b94b641600e6bc104	
R2-S4	review/historical_R12_previews/ROI_R12_Opportunity_Preview.png	五张旧截图移至 review/historical_R12_previews，字节不变	YES	SHA-256 6cce35a2b08056ea4c7f31314bb9fb3ee93ed57b546d2c9835e99f9ba4ce36c9	
R2-S5	review/historical_R12_previews/ROI_R12_Overview_Preview.png	五张旧截图移至 review/historical_R12_previews，字节不变	YES	SHA-256 011295f42d3a6633a88e3855d86cd5cb5bdb273c7e668903455fcfa7b7bf4b88	
R3-S6	review/original_R11_Review_Package.zip	旧截图仅为历史证据	YES	embedded original R11 4 PNG; original R10 5 PNG nested inside immutable archive	
R2-REPORT10	ROI_design_docs/ROI_R10_Change_and_Acceptance.md	旧模拟批准/应用测试只能作为历史申报	PARTIAL	ROI_design_docs/ROI_R10_Change_and_Acceptance.md:L9; ROI_design_docs/ROI_R10_Change_and_Acceptance.md:L25; ROI_design_docs/ROI_R10_Change_and_Acceptance.md:L40	F03表仍写“沙盒模拟批准/拒绝、应用计划及回执”；F04仍称改期回执已贯通；后文历史限定存在但局部没有明确历史版本标签，建议单独标旧路径已撤回
R2-DIFF47	review/round2_exact_changes.diff	完整逐字前后	PARTIAL	L1216-1850; R2-H47	旧R10检查JSON无末尾换行，diff L1847 出现 -}+ 拼接；严格重放失败，内存拆分后可重建，不改原diff
R3-LOG	review/round3_local_checks.json	每个版本10条退出边实际按钮点击	PARTIAL	#/0/actual/branches; #/1/actual/branches	汇总记录存在；缺逐条原日志与完整执行绑定，见J8；本轮补测不回填历史
R2-Q5	review/round2_rectification_report.md	原评审稿实际为 FAIL_REPORTED，与 D12 一致	YES	review/round2_rectification_report.md:L6; review/round1_review.md byte equal	
R2-Q4	review/round2_rectification_report.md	4项完全未映射 M04/M05/M09/M15；2项部分映射 M07	YES	review/round2_rectification_report.md:L7; ROI_design_docs/ROI_Metric_Dictionary_v0.1.csv byte equal	
R3-02C	review/round3_rectification_report.md	R11工件缺失阻断从当前清单删除	YES	review/round3_rectification_report.md:L71; L94-101	核对当前清单文本，不裁决J4
R3-M1	MANIFEST.sha256	新MANIFEST	YES	66 entries; SHA-256 731e2c53f2631d8b702c2032a848f43283ff74b8b0486ab0242e46226d8d4762	
R3-M2	ROI_R11_package/ROI_R11_MANIFEST.sha256	新MANIFEST	YES	4 entries; SHA-256 826582c7c041f0c4d1851eb85894aa6fe1371b8a02f5f0d5b4a0e0b3f2553f55	
R3-M3	ROI_R12_package/ROI_R12_MANIFEST.sha256	新MANIFEST	YES	6 entries; SHA-256 cc723aff18703e6208d24253c3fc7c66149fd64ba417e6dbe38cc36d985f6093	
R3-M4	TRS_v0.9.0-rc2/MANIFEST.sha256	新MANIFEST	YES	20 entries; SHA-256 4916fc9a0343effe99d8acf44105b9ec2135f1ae3ae07d5a439e3c5211f7ea62	
```

### 完整 diff 差异块对账（94项）

```tsv
change_id	file	claimed_effect	present_in_round3_bytes	evidence_locator	note
R2-H01	ROI_R12_package/ROI_R12_Browser_Checks.json	@@ -2,107 +2,560 @@	YES	review/round2_exact_changes.diff:L3-664; ROI_R12_package/ROI_R12_Browser_Checks.json	added lines present 554/554; exact line test, not semantic equivalence
R2-H02	ROI_R12_package/ROI_R12_Change_and_Acceptance.md	@@ -13,18 +13,18 @@	YES	review/round2_exact_changes.diff:L667-688; ROI_R12_package/ROI_R12_Change_and_Acceptance.md	added lines present 3/3; exact line test, not semantic equivalence
R2-H03	ROI_R12_package/ROI_R12_Change_and_Acceptance.md	@@ -32,3 +32,13 @@	YES	review/round2_exact_changes.diff:L689-702; ROI_R12_package/ROI_R12_Change_and_Acceptance.md	added lines present 10/10; exact line test, not semantic equivalence
R2-H04	ROI_R12_package/ROI_R12_MANIFEST.sha256	@@ -1,12 +1,6 @@	PARTIAL	review/round2_exact_changes.diff:L705-723; ROI_R12_package/ROI_R12_MANIFEST.sha256	added lines present 4/6; exact line test, not semantic equivalence; superseded/edited later, see file-level semantic ledger
R2-H05	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -11,24 +11,17 @@	YES	review/round2_exact_changes.diff:L726-755; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 5/5; exact line test, not semantic equivalence
R2-H06	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -368,7 +361,7 @@	YES	review/round2_exact_changes.diff:L756-764; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H07	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -405,7 +398,8 @@	YES	review/round2_exact_changes.diff:L765-774; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H08	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -432,7 +426,7 @@	YES	review/round2_exact_changes.diff:L775-783; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H09	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -484,7 +478,8 @@	YES	review/round2_exact_changes.diff:L784-793; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H10	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -511,7 +506,7 @@	YES	review/round2_exact_changes.diff:L794-802; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H11	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -550,7 +545,8 @@	YES	review/round2_exact_changes.diff:L803-812; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H12	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -577,7 +573,7 @@	YES	review/round2_exact_changes.diff:L813-821; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H13	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -596,7 +592,8 @@	YES	review/round2_exact_changes.diff:L822-831; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H14	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -623,7 +620,7 @@	YES	review/round2_exact_changes.diff:L832-840; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H15	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -642,7 +639,8 @@	YES	review/round2_exact_changes.diff:L841-850; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H16	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -669,7 +667,7 @@	YES	review/round2_exact_changes.diff:L851-859; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H17	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -700,7 +698,8 @@	YES	review/round2_exact_changes.diff:L860-869; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H18	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -727,7 +726,7 @@	YES	review/round2_exact_changes.diff:L870-878; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H19	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -746,7 +745,8 @@	YES	review/round2_exact_changes.diff:L879-888; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H20	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -773,7 +773,7 @@	YES	review/round2_exact_changes.diff:L889-897; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H21	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -831,7 +831,8 @@	YES	review/round2_exact_changes.diff:L898-907; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H22	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -858,7 +859,7 @@	YES	review/round2_exact_changes.diff:L908-916; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H23	ROI_R12_package/ROI_R12_Market_Evidence.json	@@ -889,7 +890,8 @@	YES	review/round2_exact_changes.diff:L917-926; ROI_R12_package/ROI_R12_Market_Evidence.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H24	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -389,7 +389,7 @@	YES	review/round2_exact_changes.diff:L929-937; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H25	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -426,7 +426,8 @@	YES	review/round2_exact_changes.diff:L938-947; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H26	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -453,7 +454,7 @@	YES	review/round2_exact_changes.diff:L948-956; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H27	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -505,7 +506,8 @@	YES	review/round2_exact_changes.diff:L957-966; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H28	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -532,7 +534,7 @@	YES	review/round2_exact_changes.diff:L967-975; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H29	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -571,7 +573,8 @@	YES	review/round2_exact_changes.diff:L976-985; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H30	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -598,7 +601,7 @@	YES	review/round2_exact_changes.diff:L986-994; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H31	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -617,7 +620,8 @@	YES	review/round2_exact_changes.diff:L995-1004; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H32	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -644,7 +648,7 @@	YES	review/round2_exact_changes.diff:L1005-1013; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H33	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -663,7 +667,8 @@	YES	review/round2_exact_changes.diff:L1014-1023; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H34	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -690,7 +695,7 @@	YES	review/round2_exact_changes.diff:L1024-1032; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H35	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -721,7 +726,8 @@	YES	review/round2_exact_changes.diff:L1033-1042; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H36	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -748,7 +754,7 @@	YES	review/round2_exact_changes.diff:L1043-1051; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H37	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -767,7 +773,8 @@	YES	review/round2_exact_changes.diff:L1052-1061; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H38	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -794,7 +801,7 @@	YES	review/round2_exact_changes.diff:L1062-1070; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H39	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -852,7 +859,8 @@	YES	review/round2_exact_changes.diff:L1071-1080; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H40	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -879,7 +887,7 @@	YES	review/round2_exact_changes.diff:L1081-1089; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 1/1; exact line test, not semantic equivalence
R2-H41	ROI_R12_package/ROI_R12_Opportunity_Registry.json	@@ -910,7 +918,8 @@	YES	review/round2_exact_changes.diff:L1090-1099; ROI_R12_package/ROI_R12_Opportunity_Registry.json	added lines present 2/2; exact line test, not semantic equivalence
R2-H42	ROI_R12_package/ROI_R12_Snapshot.json	@@ -10,22 +10,15 @@	YES	review/round2_exact_changes.diff:L1102-1129; ROI_R12_package/ROI_R12_Snapshot.json	added lines present 5/5; exact line test, not semantic equivalence
R2-H43	ROI_R12_package/Research_Intelligence_R12_Prototype.html	@@ -3,7 +3,7 @@	YES	review/round2_exact_changes.diff:L1132-1140; ROI_R12_package/Research_Intelligence_R12_Prototype.html	added lines present 1/1; exact line test, not semantic equivalence
R2-H44	ROI_R12_package/Research_Intelligence_R12_Prototype.html	@@ -65,15 +65,15 @@	YES	review/round2_exact_changes.diff:L1141-1161; ROI_R12_package/Research_Intelligence_R12_Prototype.html	added lines present 5/5; exact line test, not semantic equivalence
R2-H45	ROI_R12_package/Research_Intelligence_R12_Prototype.html	@@ -83,26 +83,28 @@	PARTIAL	review/round2_exact_changes.diff:L1162-1199; ROI_R12_package/Research_Intelligence_R12_Prototype.html	added lines present 9/11; exact line test, not semantic equivalence; superseded/edited later, see file-level semantic ledger
R2-H46	ROI_R12_package/Research_Intelligence_R12_Prototype.html	@@ -124,10 +126,10 @@	YES	review/round2_exact_changes.diff:L1200-1213; ROI_R12_package/Research_Intelligence_R12_Prototype.html	added lines present 3/3; exact line test, not semantic equivalence
R2-H47	ROI_design_docs/ROI_R10_Browser_Checks.json	@@ -2,103 +2,537 @@	PARTIAL	review/round2_exact_changes.diff:L1216-1850; review/ROI_R10_Browser_Checks.json	added lines present 507/531; exact line test, not semantic equivalence; superseded/edited later, see file-level semantic ledger
R2-H48	ROI_design_docs/ROI_R10_Change_and_Acceptance.md	@@ -4,25 +4,25 @@	YES	review/round2_exact_changes.diff:L1853-1887; ROI_design_docs/ROI_R10_Change_and_Acceptance.md	added lines present 9/9; exact line test, not semantic equivalence
R2-H49	ROI_design_docs/ROI_R10_Change_and_Acceptance.md	@@ -31,3 +31,13 @@	YES	review/round2_exact_changes.diff:L1888-1901; ROI_design_docs/ROI_R10_Change_and_Acceptance.md	added lines present 10/10; exact line test, not semantic equivalence
R2-H50	ROI_design_docs/Research_Intelligence_R10_Prototype.html	@@ -65,15 +65,15 @@	YES	review/round2_exact_changes.diff:L1904-1924; ROI_design_docs/Research_Intelligence_R10_Prototype.html	added lines present 5/5; exact line test, not semantic equivalence
R3-H01	review/ROI_R10_Browser_Checks.json	@@ -15,7 +15,7 @@	YES	review/round3_exact_changes.diff:L3-11; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H02	review/ROI_R10_Browser_Checks.json	@@ -37,7 +37,7 @@	YES	review/round3_exact_changes.diff:L12-20; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H03	review/ROI_R10_Browser_Checks.json	@@ -59,7 +59,7 @@	YES	review/round3_exact_changes.diff:L21-29; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H04	review/ROI_R10_Browser_Checks.json	@@ -81,7 +81,7 @@	YES	review/round3_exact_changes.diff:L30-38; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H05	review/ROI_R10_Browser_Checks.json	@@ -103,7 +103,7 @@	YES	review/round3_exact_changes.diff:L39-47; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H06	review/ROI_R10_Browser_Checks.json	@@ -125,7 +125,7 @@	YES	review/round3_exact_changes.diff:L48-56; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H07	review/ROI_R10_Browser_Checks.json	@@ -147,7 +147,7 @@	YES	review/round3_exact_changes.diff:L57-65; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H08	review/ROI_R10_Browser_Checks.json	@@ -169,7 +169,7 @@	YES	review/round3_exact_changes.diff:L66-74; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H09	review/ROI_R10_Browser_Checks.json	@@ -191,7 +191,7 @@	YES	review/round3_exact_changes.diff:L75-83; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H10	review/ROI_R10_Browser_Checks.json	@@ -213,7 +213,7 @@	YES	review/round3_exact_changes.diff:L84-92; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H11	review/ROI_R10_Browser_Checks.json	@@ -235,7 +235,7 @@	YES	review/round3_exact_changes.diff:L93-101; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H12	review/ROI_R10_Browser_Checks.json	@@ -257,7 +257,7 @@	YES	review/round3_exact_changes.diff:L102-110; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H13	review/ROI_R10_Browser_Checks.json	@@ -279,7 +279,7 @@	YES	review/round3_exact_changes.diff:L111-119; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H14	review/ROI_R10_Browser_Checks.json	@@ -301,7 +301,7 @@	YES	review/round3_exact_changes.diff:L120-128; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H15	review/ROI_R10_Browser_Checks.json	@@ -323,7 +323,7 @@	YES	review/round3_exact_changes.diff:L129-137; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H16	review/ROI_R10_Browser_Checks.json	@@ -345,7 +345,7 @@	YES	review/round3_exact_changes.diff:L138-146; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H17	review/ROI_R10_Browser_Checks.json	@@ -367,7 +367,7 @@	YES	review/round3_exact_changes.diff:L147-155; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H18	review/ROI_R10_Browser_Checks.json	@@ -390,7 +390,7 @@	YES	review/round3_exact_changes.diff:L156-164; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H19	review/ROI_R10_Browser_Checks.json	@@ -413,7 +413,7 @@	YES	review/round3_exact_changes.diff:L165-173; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H20	review/ROI_R10_Browser_Checks.json	@@ -435,7 +435,7 @@	YES	review/round3_exact_changes.diff:L174-182; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H21	review/ROI_R10_Browser_Checks.json	@@ -457,7 +457,7 @@	YES	review/round3_exact_changes.diff:L183-191; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H22	review/ROI_R10_Browser_Checks.json	@@ -479,7 +479,7 @@	YES	review/round3_exact_changes.diff:L192-200; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H23	review/ROI_R10_Browser_Checks.json	@@ -501,7 +501,7 @@	YES	review/round3_exact_changes.diff:L201-209; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H24	review/ROI_R10_Browser_Checks.json	@@ -523,7 +523,7 @@	YES	review/round3_exact_changes.diff:L210-218; review/ROI_R10_Browser_Checks.json	added lines present 1/1; exact line test, not semantic equivalence
R3-H25	ROI_R11_package/ROI_R11_Browser_Checks.json	@@ -2,89 +2,468 @@	YES	review/round3_exact_changes.diff:L221-772; ROI_R11_package/ROI_R11_Browser_Checks.json	added lines present 462/462; exact line test, not semantic equivalence
R3-H26	ROI_R11_package/ROI_R11_Change_and_Acceptance.md	@@ -12,7 +12,7 @@	YES	review/round3_exact_changes.diff:L775-783; ROI_R11_package/ROI_R11_Change_and_Acceptance.md	added lines present 1/1; exact line test, not semantic equivalence
R3-H27	ROI_R11_package/ROI_R11_Change_and_Acceptance.md	@@ -21,9 +21,23 @@	YES	review/round3_exact_changes.diff:L784-808; ROI_R11_package/ROI_R11_Change_and_Acceptance.md	added lines present 15/15; exact line test, not semantic equivalence
R3-H28	ROI_R11_package/ROI_R11_MANIFEST.sha256	@@ -1,9 +1,4 @@	YES	review/round3_exact_changes.diff:L811-823; ROI_R11_package/ROI_R11_MANIFEST.sha256	added lines present 3/3; exact line test, not semantic equivalence
R3-H29	ROI_R11_package/Research_Intelligence_R11_Prototype.html	@@ -65,10 +65,10 @@	YES	review/round3_exact_changes.diff:L826-840; ROI_R11_package/Research_Intelligence_R11_Prototype.html	added lines present 4/4; exact line test, not semantic equivalence
R3-H30	ROI_R11_package/Research_Intelligence_R11_Prototype.html	@@ -83,26 +83,28 @@	YES	review/round3_exact_changes.diff:L841-878; ROI_R11_package/Research_Intelligence_R11_Prototype.html	added lines present 11/11; exact line test, not semantic equivalence
R3-H31	ROI_R12_package/ROI_R12_Change_and_Acceptance.md	@@ -42,3 +42,6 @@	YES	review/round3_exact_changes.diff:L881-887; ROI_R12_package/ROI_R12_Change_and_Acceptance.md	added lines present 3/3; exact line test, not semantic equivalence
R3-H32	ROI_R12_package/ROI_R12_MANIFEST.sha256	@@ -1,6 +1,6 @@	YES	review/round3_exact_changes.diff:L890-898; ROI_R12_package/ROI_R12_MANIFEST.sha256	added lines present 2/2; exact line test, not semantic equivalence
R3-H33	ROI_R12_package/Research_Intelligence_R12_Prototype.html	@@ -89,10 +89,10 @@	YES	review/round3_exact_changes.diff:L901-913; ROI_R12_package/Research_Intelligence_R12_Prototype.html	added lines present 2/2; exact line test, not semantic equivalence
R3-H34	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	@@ -4,7 +4,7 @@	YES	review/round3_exact_changes.diff:L916-924; ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	added lines present 1/1; exact line test, not semantic equivalence
R3-H35	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	@@ -21,7 +21,7 @@	YES	review/round3_exact_changes.diff:L925-933; ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	added lines present 1/1; exact line test, not semantic equivalence
R3-H36	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	@@ -61,7 +61,7 @@	YES	review/round3_exact_changes.diff:L934-942; ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	added lines present 1/1; exact line test, not semantic equivalence
R3-H37	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	@@ -70,7 +70,7 @@	YES	review/round3_exact_changes.diff:L943-951; ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	added lines present 1/1; exact line test, not semantic equivalence
R3-H38	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	@@ -105,7 +105,7 @@	YES	review/round3_exact_changes.diff:L952-960; ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	added lines present 1/1; exact line test, not semantic equivalence
R3-H39	ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	@@ -133,6 +133,8 @@	YES	review/round3_exact_changes.diff:L961-970; ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md	added lines present 3/3; exact line test, not semantic equivalence
R3-H40	ROI_design_docs/ROI_R09_Product_Review.md	@@ -3,7 +3,7 @@	YES	review/round3_exact_changes.diff:L973-981; ROI_design_docs/ROI_R09_Product_Review.md	added lines present 1/1; exact line test, not semantic equivalence
R3-H41	ROI_design_docs/ROI_R09_Product_Review.md	@@ -26,7 +26,7 @@	YES	review/round3_exact_changes.diff:L982-990; ROI_design_docs/ROI_R09_Product_Review.md	added lines present 1/1; exact line test, not semantic equivalence
R3-H42	ROI_design_docs/ROI_R10_Change_and_Acceptance.md	@@ -41,3 +41,6 @@	YES	review/round3_exact_changes.diff:L993-999; ROI_design_docs/ROI_R10_Change_and_Acceptance.md	added lines present 3/3; exact line test, not semantic equivalence
R3-H43	ROI_design_docs/ROI_Web_Agent_Integration_Design_v0.1.md	@@ -55,7 +55,7 @@	YES	review/round3_exact_changes.diff:L1002-1010; ROI_design_docs/ROI_Web_Agent_Integration_Design_v0.1.md	added lines present 1/1; exact line test, not semantic equivalence
R3-H44	review/round3_local_checks.json	@@ -0,0 +1,118 @@	YES	review/round3_exact_changes.diff:L1014-1132; review/round3_local_checks.json	added lines present 118/118; exact line test, not semantic equivalence
```

### 差异块重放与未申报变更

R2 50块、R3 44块；严格重放93块精确匹配。R2-H47（review/round2_exact_changes.diff L1216–1850，L1847 `-}+` 拼接）不能原样重放：旧JSON无末尾换行，生成差异时拼接旧末行与新增行。仅在内存拆分后可精确重建目标字节，原diff保持不动。证据 J2_hunk_replay.json、J2_malformed_diff_normalization.json。开发者状态 FAIL_REPORTED（原diff格式）。

R2旧改动部分被R3合法替换：H04 R12 MANIFEST 两项摘要更新；H45 生命周期分支及落点再次统一；H47 R10 24条raw_artifact引用更正。R3 44块均保留。不是无申报删除。逐块位置见上表及重放JSON。

字节路径比较见 J2_inventory.json。未被文本diff逐字记录的18个路径事件：R2 14个（根MANIFEST、五截图旧路径删除与新路径增加共10、R2 diff/report/localchecks新增）；R3 4个（根MANIFEST、恢复知识种子原字节、R3 diff/report新增）。原R11二进制新增在diff有摘要说明。对可获得基线及当前工件，未发现无法解释的额外实质改动；不等于对缺失历史源文件完成审计。原R11 9项、嵌套R10 25项，R3整包66、R11 4、R12 6、TRS 20，均复算0失败（J2_manifest_checks.json）；TRS连MANIFEST共21文件与R1字节相等，五张历史截图字节相等。

四项PARTIAL：R12 25条raw_artifact指向改写后的JSON却使用原JSON摘要，需后续授权纠正引用到原始证据ZIP及内部路径，保留原字节；R10报告L9/L10/L25旧模拟路径虽有L40全局历史限定，仍应加局部历史标识；R2 diff格式缺陷；R3汇总证据不充分。均未回写。

## J8 第3轮探针证据形态

D12_Acceptance.md L3、L66；r3/review/round3_local_checks.json#/0、#/1；round3_recovered_test.py L8–12（恢复自/tmp/roi3/test.py，原历史shell调用未保存）。

| D12字段 | 原两条记录情况 |
|---|---|
| test_id | 缺逐项ID，仅version |
| WP | 缺 |
| protocol/version | version为原型轮次，不是测试协议版本 |
| source revision | artifact_sha256存在且绑定HTML字节，但无逐分支独立记录 |
| environment/identity | 浏览器版本、环境存在，执行身份缺失 |
| expected | 缺独立期望表 |
| actual | 汇总成功分支对和两个true；无逐分支状态/事件/点击日志 |
| exit status | node_check=0仅语法检查；缺逐分支退出状态 |
| 原始日志/工件摘要 | HTML摘要存在；缺逐分支原始日志及其摘要 |
| time | 版本级时间存在；缺逐分支时间 |
| limitations | 汇总限制存在 |
| executor | 缺 |
| independent reviewer | UNASSIGNED存在，不是独立复核 |

结论：FAIL_REPORTED（证据形态）。旧10对分支实际由成功断言后out.push返回，属于测试执行的汇总自述，不纯粹是期望值；但期望来自lcBranches自身，存在循环覆盖口径风险，且没有保存每步实测。旧脚本直接注入源状态，DOM click，正负路径及终态阻断直接JS调用，不是完整用户点击路径。原shell命令不可追溯，不冒称已恢复。

### 恢复的第三轮执行代码（原文）

```python
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,re,subprocess,tempfile,hashlib,datetime
root=Path('/tmp/roi3/new'); results=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for ver in [11,12]:
  f=root/f'ROI_R{ver}_package'/f'Research_Intelligence_R{ver}_Prototype.html'; s=f.read_text(); js=re.findall(r'<script[^>]*>(.*?)</script>',s,re.S)[0]; tmp=Path('/tmp/roi3')/f'r{ver}.js';tmp.write_text(js);subprocess.run(['node','--check',str(tmp)],check=True)
  p=b.new_page(viewport={'width':1536,'height':1024}); p.route('**/*',lambda r:r.abort()); errs=[];p.on('pageerror',lambda e:errs.append(str(e)));p.set_content(s,wait_until='load');
  v=p.evaluate('''() => { mode='demo'; let out=[]; for(const [src,targets] of Object.entries(lcBranches)){for(const target of targets){let x=LK[0];x.state=src;x.result=null;x.events=[];route='lifecycle';lifecycleId=x.id;render();let button=Array.from(document.querySelectorAll('button')).find(b=>b.textContent.trim()==='模拟 '+target);if(!button)throw Error('missing button '+target+' at '+src);button.click();if(x.state!==target||x.events.at(-1).to!==target)throw Error('wrong target');let n=x.events.length;lcStep(x.id,target,'NEXT');if(x.events.length!==n||x.state!==target)throw Error('terminal escape');out.push([src,target]);}} for(const result of ['PASS','REJECT']){let x=LK[0];x.state=LST[0];x.result=null;x.events=[];for(let i=0;i<6;i++)lcStep(x.id,x.state,'NEXT');lcStep(x.id,x.state,result);if(result==='PASS'){lcStep(x.id,x.state,'NEXT');lcStep(x.id,x.state,'NEXT')}else{lcStep(x.id,x.state,'NEXT');if(x.state!=='DEMO-EVALUATED')throw Error('negative advanced');lcStep(x.id,x.state,'CLOSE_NEGATIVE')}if(x.state!=='DEMO-CLOSED')throw Error('closure failed');} let prop=makeProposal();decideProposal(prop.id,true);applyProposal(prop.id);if(prop.status!=='HOLD'||prop.required_authorization!=='UNKNOWN'||prop.expiry!=='UNKNOWN')throw Error('proposal');return {branches:out,positive_negative:true,proposal_hold:true};}'''); assert not errs,errs
  results.append({'version':ver,'artifact_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'node_check':0,'browser':b.version,'environment':'local Chromium set_content; network aborted; 1536x1024','time':datetime.datetime.now(datetime.timezone.utc).isoformat(),'actual':v,'page_errors':errs,'status':'PASS_REPORTED','independent_reviewer':'UNASSIGNED','limitations':'targeted UI branch clicks and direct JS probes; not full regression, no actual authorization or external execution; IA-T17 substitute NOT_RUN'});p.close()
 b.close()
(root/'review/round3_local_checks.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n');print(json.dumps(results,ensure_ascii=False))
```

### 本轮可复现执行代码（实际运行）

命令：`python /mnt/data/ROI_Round4_Developer_SelfAudit/j8_replay.py /tmp/roi4/r3 /mnt/data/ROI_Round4_Developer_SelfAudit/j8_logs`。固定独立期望10边，R11/R12分别实际Playwright按钮点击，记录before、onclick、after_click、事件与after_next；当前测试退出码是测试harness结果，不冒充历史OS退出码。仍直接注入源状态，NEXT直接JS；未完整逐级点击，未重测旧正负向与proposal汇总的全量历史检查，不是P010/P016测试。WP未绑定，真实执行者身份无法独立证明，复核者UNASSIGNED。

```python
import json, hashlib, datetime, subprocess, re, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
branches=[('DISCOVERED','EXPIRED'),('SCREENED','DECLINED'),('SCREENED','EXPIRED'),('SELECTED','EXPIRED')]+[(s,'TERMINATED') for s in ['AUTHORIZED','TEAM_CONFIRMED','ACTIVE','DELIVERED','EVALUATED','REHEARSED']]
rows=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for v in (11,12):
  f=root/f'ROI_R{v}_package'/f'Research_Intelligence_R{v}_Prototype.html'; html=f.read_bytes(); js=re.findall(r'<script[^>]*>(.*?)</script>',html.decode(),re.S)[0]
  with tempfile.TemporaryDirectory() as tmp:
   j=Path(tmp)/'script.js';j.write_text(js); node=subprocess.run(['node','--check',str(j)],capture_output=True,text=True)
  for i,(s,t) in enumerate(branches,1):
   tid=f'ROI-R{v}-R4-EXIT-{i:02}'; src='DEMO-'+s; target='DEMO-'+t; errors=[]; console=[]; stamp=now(); p=b.new_page(viewport={'width':1536,'height':1024});p.route('**/*',lambda r:r.abort());p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda m:console.append({'type':m.type,'text':m.text}));log={'test_id':tid,'time':stamp,'setup':'direct JS synthetic source-state injection; not preceding UI path','selector':'button role / exact name: 模拟 '+target,'source':src,'target':target,'node_exit':node.returncode,'node_stderr':node.stderr}; rc=1
   try:
    p.set_content(html.decode(),wait_until='load');p.evaluate('''src=>{mode='demo';let x=LK[0];x.state=src;x.result=null;x.events=[];route='lifecycle';lifecycleId=x.id;render()}''',src)
    log['before']=p.evaluate('''()=>({state:LK[0].state,events:LK[0].events})'''); loc=p.get_by_role('button',name='模拟 '+target,exact=True);log['selector_count']=loc.count();log['onclick']=loc.get_attribute('onclick');loc.click(timeout=3000)
    log['after_click']=p.evaluate('''()=>({state:LK[0].state,events:LK[0].events,terminal_text:document.body.innerText.includes('演练终态')})''');p.evaluate('''()=>lcStep(LK[0].id,LK[0].state,'NEXT')''');log['after_next']=p.evaluate('''()=>({state:LK[0].state,events:LK[0].events})'''); a=log['after_click'];e=a['events'];assert log['before']['state']==src and a['state']==target and len(e)==1 and e[0]['from']==src and e[0]['to']==target and e[0]['mode']=='SIMULATED' and a['terminal_text'] and log['after_next']['state']==target and log['after_next']['events']==e and not errors and node.returncode==0;rc=0
   except Exception as e:log['exception']=repr(e)
   finally:
    log['page_errors']=errors;log['console']=console;log['exit_status']=rc;p.close()
   lf=out/(tid+'.json');lf.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n');rows.append({'test_id':tid,'WP':'UNKNOWN (local prototype self-test; no authorized TRS WP binding)','protocol_version':'Round4 exit replay v1; D12 evidence field structure; not a D12 gate','source_revision':sha(html),'environment_identity':f'Chromium {b.version}; Playwright set_content; 1536x1024; network aborted; current developer session','branch':[src,target],'expected':{'state':target,'one_event_from':src,'one_event_to':target,'terminal_no_change':True,'page_errors':[]},'actual':{k:log.get(k) for k in ('before','selector_count','onclick','after_click','after_next','page_errors','exception')},'exit_status':rc,'raw_artifact':lf.name,'raw_artifact_sha256':sha(lf.read_bytes()),'time':stamp,'limitations':'direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution','executor':'current ChatGPT developer self-audit session; human identity not asserted','independent_reviewer':'UNASSIGNED','status':'PASS_REPORTED' if rc==0 else 'FAIL_REPORTED'})
 b.close()
(out/'j8_results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n');print('rows',len(rows),'passed',sum(r['exit_status']==0 for r in rows));sys.exit(int(any(r['exit_status'] for r in rows)))
```

### 逐分支原始结果20条（全部，不省略）

```tsv
test_id	branch	expected	actual	exit_status	raw_artifact_sha256	time_utc	limitations	status
ROI-R11-R4-EXIT-01	DEMO-DISCOVERED→DEMO-EXPIRED	DEMO-EXPIRED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-EXPIRED; event=DEMO-DISCOVERED→DEMO-EXPIRED; events=1; NEXT=DEMO-EXPIRED, events=1; errors=0	0	143e778e846d7979c0f01909c65546beeaf25c596b0dcde2ed4f2fbf9582c978	2026-12-05T02:32:45.511896+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R11-R4-EXIT-02	DEMO-SCREENED→DEMO-DECLINED	DEMO-DECLINED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-DECLINED; event=DEMO-SCREENED→DEMO-DECLINED; events=1; NEXT=DEMO-DECLINED, events=1; errors=0	0	2d7a136e0ef101b47c9fe6d866d1569fa7930b60965a0a8d664cb64bf3e5479c	2026-12-05T02:32:45.978057+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R11-R4-EXIT-03	DEMO-SCREENED→DEMO-EXPIRED	DEMO-EXPIRED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-EXPIRED; event=DEMO-SCREENED→DEMO-EXPIRED; events=1; NEXT=DEMO-EXPIRED, events=1; errors=0	0	9ba7f1cb44d6be4f407c5b188b3baf520930b51ab932052bb96fd1e8b08a4624	2026-12-05T02:32:46.294290+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R11-R4-EXIT-04	DEMO-SELECTED→DEMO-EXPIRED	DEMO-EXPIRED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-EXPIRED; event=DEMO-SELECTED→DEMO-EXPIRED; events=1; NEXT=DEMO-EXPIRED, events=1; errors=0	0	00f64a58f4f34fc15fbc9914f2e5742952fb390bc1236b47e3ace0178bbe7597	2026-12-05T02:32:46.575772+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R11-R4-EXIT-05	DEMO-AUTHORIZED→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-AUTHORIZED→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	fbb777291bc11c4c731e8a740e69de18021cf5b50ee415543f5d1bb49334fbe4	2026-12-05T02:32:46.826012+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R11-R4-EXIT-06	DEMO-TEAM_CONFIRMED→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-TEAM_CONFIRMED→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	566827eb16b819a899d46425738f2e52a2fa4086db21f1e3c807a81bd47dabd7	2026-12-05T02:32:47.055994+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R11-R4-EXIT-07	DEMO-ACTIVE→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-ACTIVE→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	7e673e87b818177cc4988c419c645c26d4afe1ccae33a8eac160822216f1239c	2026-12-05T02:32:47.305991+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R11-R4-EXIT-08	DEMO-DELIVERED→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-DELIVERED→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	6817761cba1002d899b8ce2f4e081625e82c4b39d2d672b35508cd27f3afa482	2026-12-05T02:32:47.556158+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R11-R4-EXIT-09	DEMO-EVALUATED→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-EVALUATED→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	05132a383b69838586a8e4435120319355c4569d0e7f7c2462448a5d310429bb	2026-12-05T02:32:47.807645+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R11-R4-EXIT-10	DEMO-REHEARSED→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-REHEARSED→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	7910521356e3fb8089af7a0ba1aa80aef54ccc646c7553fdbd7336b458ae4451	2026-12-05T02:32:48.105208+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R12-R4-EXIT-01	DEMO-DISCOVERED→DEMO-EXPIRED	DEMO-EXPIRED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-EXPIRED; event=DEMO-DISCOVERED→DEMO-EXPIRED; events=1; NEXT=DEMO-EXPIRED, events=1; errors=0	0	0e66ff159741889fdab18dd28ea838a4feeab2c3c5e926c0cf91da4db2125502	2026-12-05T02:32:48.382452+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R12-R4-EXIT-02	DEMO-SCREENED→DEMO-DECLINED	DEMO-DECLINED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-DECLINED; event=DEMO-SCREENED→DEMO-DECLINED; events=1; NEXT=DEMO-DECLINED, events=1; errors=0	0	3b3ed9d087d6bec5597ed050cfe4ef37dbafc4ee7d587e8649ff09a23caa2327	2026-12-05T02:32:48.665011+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R12-R4-EXIT-03	DEMO-SCREENED→DEMO-EXPIRED	DEMO-EXPIRED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-EXPIRED; event=DEMO-SCREENED→DEMO-EXPIRED; events=1; NEXT=DEMO-EXPIRED, events=1; errors=0	0	3f25eba1e2fded3f40513aaff2ed3e548d341e839b7eb96831cb1ac597eb44f0	2026-12-05T02:32:48.906335+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R12-R4-EXIT-04	DEMO-SELECTED→DEMO-EXPIRED	DEMO-EXPIRED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-EXPIRED; event=DEMO-SELECTED→DEMO-EXPIRED; events=1; NEXT=DEMO-EXPIRED, events=1; errors=0	0	91318c708fb796d492dbf808bb05a8f8658dc5b0246f85323ac9bd0bb934240e	2026-12-05T02:32:49.172053+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R12-R4-EXIT-05	DEMO-AUTHORIZED→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-AUTHORIZED→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	b87d89288bdfa1639eabc92b9ac042cc3cffd5cdad899f6fbda54bb87a36438b	2026-12-05T02:32:49.438531+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R12-R4-EXIT-06	DEMO-TEAM_CONFIRMED→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-TEAM_CONFIRMED→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	22a071a9c1156d8a313633ded1e5cd998e8bd88080853bc892820142eb6a52ac	2026-12-05T02:32:49.685007+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R12-R4-EXIT-07	DEMO-ACTIVE→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-ACTIVE→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	9fc38ef7bcc6226c1abc43380a238bb05dc79713de204b3fbc8201c5eac63e3a	2026-12-05T02:32:49.956930+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R12-R4-EXIT-08	DEMO-DELIVERED→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-DELIVERED→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	54550050d47d2774cefc4c620399c28b7202d9b759544722f0567dc3f0454736	2026-12-05T02:32:50.257352+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R12-R4-EXIT-09	DEMO-EVALUATED→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-EVALUATED→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	d85d7ad7a23c6144075e7457bac7dd74bdc838a6fab140a3aebcd9f8ffd512f2	2026-12-05T02:32:50.521813+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
ROI-R12-R4-EXIT-10	DEMO-REHEARSED→DEMO-TERMINATED	DEMO-TERMINATED; one SIMULATED event; terminal NEXT no change; page_errors=[]	DEMO-TERMINATED; event=DEMO-REHEARSED→DEMO-TERMINATED; events=1; NEXT=DEMO-TERMINATED, events=1; errors=0	0	8ae6f34ffadfb5d5f304bb545530aa4b3159a4da2811cced42d34eb9fc8654f1	2026-12-05T02:32:50.793507+00:00	direct source-state injection; actual Playwright click; terminal NEXT direct JS; no full path, real authorization or production execution	PASS_REPORTED
```

完整原始记录 `j8_logs/j8_results.json` 和每个test_id对应JSON，逐项工件、日志SHA、时间、执行者声明和限制均保留。20/20 PASS_REPORTED；不回填旧日志、不升级门禁。

## 最终自审意见

J1历史转录PASS_REPORTED、当前对账INCONCLUSIVE；J2语义回写INCONCLUSIVE、原始diff格式FAIL_REPORTED；J8原证据形态FAIL_REPORTED、新逐分支探针PASS_REPORTED。未裁决J3/J4/J5/J6/J7/J9，未更改任何既有HOLD或未关闭项。最不能自证的是历史执行身份、命令与版本/环境的真实绑定，以及本开发者自身的独立性；现有证据不足以支持独立复核者给出VERIFIED_PASS，不代行其裁决。
