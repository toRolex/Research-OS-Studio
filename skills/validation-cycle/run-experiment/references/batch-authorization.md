# 批次授权

本文件定义共享批次授权规则，实际账本是工作区 `research-log.md`。套件内以总入口共置的版本为源，同字节分发到 `run-experiment` 包支持独立安装。

本文件只管需要占用费用、算力或作业名额的运行批次。没有显式额度时的有界首轮及其停止条件见[研究委托合同](mandate.md)；那条不占用付费资源，也不改写既有成果。

## 默认政策

工作区 `compute-policy.md` 只给下一批的起点。未配置时范围未指定，费用、算力和运行数都是 0，有效期 0 小时。它不能启动作业，也不能填进研究日志的授权状态。

## 本批确认

纯规划不写运行许可。只有用户明确确认本批运行授权，才在工作区 `research-log.md` 追加本批记录。字段复用政策名，并加上批次身份：

- scope：计划、允许写域、环境。未指定则本批不能执行。
- cost_limit、currency：有限非负费用与币种。
- compute_limit、compute_unit：有限非负算力。单位只能是 cpu-core-hour 或 gpu-device-hour，异构各写一行。
- run_limit：非负整数。run_count_basis 按场景确认：普通计划批次用 `planned-run`；研究改进补实验批次用 `attempt`。启动方只用本批已确认的 `run_count_basis`，不以 Skill、队列、默认政策或恢复覆盖它。缺失或其他值时阻塞启动。
- per_attempt_cost_limit、per_attempt_compute_limit：与累计同单位，且不大于累计上限。
- concurrency_limit：非负整数。要启动时至少为 1。
- retry_limit：每个 planned run 还能追加的 attempt 次数。重试额度不代替修复轮数。
- valid_for_hours：有限非负小时。valid_until：带时区的 ISO8601。
- batch_id、plan、mode、user_confirmation、confirmed_at、confirmation_basis、authorization_status。

禁止 unlimited、负数、NaN 和无单位。not-applicable 必须写出原因。未知项停下来问，不补默认数。

setup 不改已有研究日志。本批确认是新的授权段落，不覆盖旧批次。

## 原批次续期

过期只阻塞新的真实启动或重试。其他授权内工作独立继续；恢复会话、重新点名或本地修复都不自动续期。

- 先核对除有效期外的启动条件。仅到期且批次范围、额度和作业身份不变时，只问一次：「是否将本批 `<batch_id>` 延至 `<带时区的时刻>`？」只缺新截止时刻时请用户给该时刻，不重问原范围、费用、算力、名额或重试数。若还有越界或额度不足，一起说明实际变化；只续期不能解除这些阻塞。
- 用户明确批准前不启动，也不先写续期；同一问题已问且未答时只报告阻塞。已明确批准了匹配的截止时刻，不再确认。
- 在获准写入的 `research-log.md` 中为**原批次**追加续期记录，保留原授权段。记录该 `batch_id`、新的 `valid_until`、确认时间和用户原话／消息定位。只用可核实、该批次最新的用户确认截止时刻；必须带时区且确认时仍在未来。记录缺失、冲突或无法落账时不启动。
- 续期只替换有效截止时刻，不开新批、不改范围或上限，不重置已消耗、未知预留、运行数、并发或重试。仍须重新通过下列启动核对。

## 启动前

单编排者写账并启动。无法核实仍在跑的预留时停，不另造 runtime。

同时满足才可启动：

1. `authorization_status` 是「本批已确认」，且 `confirmation_basis` 指向用户明确允许真实执行的原话或原消息，不是计划或默认政策。
2. 当前时刻严格早于原授权或其有效续期的 `valid_until`，`scope` 覆盖本次计划、命令、写域、环境和实际副作用。范围变了就停。
3. 本次最坏费用不超过 per_attempt_cost_limit，本次最坏算力不超过 per_attempt_compute_limit。
4. 已入账消耗 + 未结算的最坏消耗预留（含在跑和实耗未知的作业）+ 本次最坏消耗 ≤ 对应累计上限。恰好等于上限可以启动。
5. 按本批 `run_count_basis` 核名额：
   - `planned-run` 按不同 `run_id` 计，同一 run 的重试沿用 `run_id`，不占新 run 名额。
   - `attempt` 名额按全部 `attempt_id` 计；每次重试用新 `attempt_id`，失败、超时、无效和运行中项均占名额。
   同时满足 `concurrency_limit`；重试另核该 run 剩余 `retry_limit`。有重试许可不等于还有 attempt 名额。两种口径下每次 attempt 都计费用和算力。
6. 未知消耗保持预留，不按 0 释放；无法核实仍在跑的预留时阻塞新启动。

## 每次留账

每次 attempt 追加：run_id、attempt_id、worst_case_estimate、started_at、finished_at、actual_consumption、result_status、artifact_paths。

时间与结果取自原始证据：启动前读取系统时钟并写最坏消耗预留；`started_at` 以实际开始为准。真实开始、结束时间和退出码随 stdout/stderr 一起保留，再据此补账。不以文件时间或估计值回填 started_at/finished_at；缺少实测字段记 unknown，不猜时间或把缺失消耗当 0。算力实测注明覆盖的是作业进程还是包含启动器；部分覆盖不代表完整实耗，未核实份额继续保留最坏预留，不释放为新的可用额度。已有预留足以覆盖本次范围时可完成已批准步骤，但日志不能将未覆盖消耗写成已闭合。

审查 session 指针、临时解析文件与缓存同样是写入，只落入已批准写域；明确列入本批 scope，或使用内存/已批准目录，不把“宿主机械副产物”当作任意路径写入许可。发现越界时保留原始证据并停下请求决定，不自行删除补救。

获准后次数、费用和算力要能与授权对上。被拒时不写 started_at，也不留下作业产物。

## 硬停

任一启动条件不满足，都停在作业前。

删除或覆盖既有实验结果同样停，等用户明确批准。批准只覆盖这一次破坏，不扩大额度。

pickup 重读真实授权、有效续期和作业状态，不自行延长 valid_until。
