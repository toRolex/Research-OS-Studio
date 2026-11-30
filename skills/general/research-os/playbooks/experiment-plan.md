# experiment-plan

用户要把已有研究问题收成有界实验计划。本路线只规划，不跑实验。

## 适用

已有问题、Proposal 或稳定方法，用户要的是计划而不是执行。材料只够写计划时走这里；用户要的是「跑完并分析」时回到入口重匹配 experiment-bridge。

## 阶段角色

Role: orchestrator

核对规划委托与写域；只有需要办理运行批次授权时才核验/确认及写账，不把运行许可当纯规划前置。

Role: analyst

计划、指标与对照设计。

## 步骤

1. 读 `skills/validation-cycle/experiment-plan/SKILL.md` 全文，并读它点名的 references 与 templates。计划内容、阶段和产出以该正文为准。不在这里重写科研流程。
2. 只读本次相关材料。未知项标缺口，不补预算数字。
3. 按叶 Skill 交付 ready 计划或 BLOCKED 草稿。若为 BLOCKED，跳过步骤 4：不为该计划询问或记入新批次及续期。
4. 只有计划 ready 且用户明确要求办理运行批次时，才用[批次授权](../references/batch-authorization.md)处理新批次、复用或续期。纯规划不办批次；没有运行许可不影响计划就绪。
5. 只把计划和 tracker 写到用户允许的路径。已有计划文件先展示差异。删除或覆盖既有实验结果时停，等另一次明确批准。
6. 交付计划后停止。本路线不启动实验，不把本批确认交给 bridge 自动开跑。

## 停止

用户拒绝运行批次授权时，只停该分支，保留规划产物，不写新的 authorization_status。交付说明计划状态和运行授权状态；本路线不启动作业。
