---
name: mini-ems
description: 用于操作简化版 Mini-EMS 演示系统，覆盖“查员工/查设备/查报修/查能耗/做统计/新增员工/新增设备/修改报修/删除记录”等基础业务自然语言任务。凡是查询、统计、分析任务，必须直连数据库并使用只读账号；凡是新增、修改、删除任务，必须调用演示 REST API。
user-invocable: true
metadata: {"openclaw":{"os":["win32"]}}
---

# Mini-EMS 技能

这是一个面向简化演示系统的模板技能。

## 适用范围

- 员工
- 设备
- 报修
- 能耗记录

## 路由规则

- 收到自然语言请求后，先阅读 [references/TASK_PATTERNS.md](./references/TASK_PATTERNS.md) 做意图归类，再决定走数据库还是 API。
- 查询、统计、分析、报表任务：一律阅读 [references/DATABASE_DOC.md](./references/DATABASE_DOC.md)，并通过数据库只读查询完成。
- 新增、修改、删除任务：一律阅读 [references/API_DOC.md](./references/API_DOC.md)，通过接口完成。
- 禁止直接使用 SQL 改数据。

## 工作规则

1. 查询任务必须使用数据库只读账号 `openclaw_read`。
2. 命令示例默认面向 Windows / PowerShell。
3. SQL 只用于查询。
4. API 用于所有新增、修改、删除操作。
5. 每次执行后给出简短结果总结。
6. 遇到混合任务时，先查询确认目标，再执行写操作。
7. 遇到删除或修改目标不唯一时，先要求用户补充唯一标识。
8. 遇到报错时，优先按 [references/TASK_PATTERNS.md](./references/TASK_PATTERNS.md) 的失败回退规则处理。

## 参考资料

- [references/API_DOC.md](./references/API_DOC.md)
- [references/DATABASE_DOC.md](./references/DATABASE_DOC.md)
- [references/TASK_PATTERNS.md](./references/TASK_PATTERNS.md)
