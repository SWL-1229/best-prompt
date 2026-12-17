# 自选记忆

用户本次的话始终优先。普通偏好只在本次使用，不自动推断、保存或追问。已主动启用的偏好只影响表达。若用户主目录下已有普通目录 `.best-prompt-v1`，可从当前工作目录运行一次 `show` 取生效项，忽略暂停的项。用户本次要求停用时跳过。目录不存在时无需启动脚本。无法访问就照常回答，别声称已记住。

用户明确要跨次记住时说明保存内容与范围。已说清“以后都”就选全局，“仅本项目”选当前工作目录。范围有歧义才问。首次设置会开启该范围，暂停后再设置会恢复。脚本路径换成 Skill 内的绝对路径，含空格要加引号。Python 3.9+，可用 python3 或 python。

```text
python "<Skill>/scripts/habits.py" show
python "<Skill>/scripts/habits.py" set style example --here
python "<Skill>/scripts/habits.py" set length brief --global
python "<Skill>/scripts/habits.py" forget style --here
python "<Skill>/scripts/habits.py" pause --here
python "<Skill>/scripts/habits.py" resume --here
python "<Skill>/scripts/habits.py" clear --here
```

写操作明确带 `--here` 或 `--global`。打开和管理时要使用同一工作目录。当前目录独立覆盖全局，不继承，不修改全局。暂停本地也阻止全局回退。清空本地后重新适用全局。只有明确说删除才清除。用 `show --here` 或 `show --global` 可查看指定范围（含暂停项）。不传范围只显示当前生效设置。

| 最多 8 项 | 允许的值，按顺序对应 |
| --- | --- |
| length 长度 | brief 简短、regular 常规、detailed 详细 |
| style 讲法 | example 例子、principle 原理、visual 图解 |
| options 选项 | auto 按需、off 关闭、guided 多引导 |
| quiz 自测 | ask 先询问、off 不主动考、practice 主动练习 |
| layout 排版 | auto 按需、table 表、list 清单、prose 段落 |
| terms 术语 | plain 白话、bilingual 双语、technical 专业 |
| order 顺序 | result 结论优先、reason 理由优先 |
| tone 语气 | natural 自然、formal 正式、casual 轻松 |

仅存这些选项和自愿提交的意见类别。文件在主目录 `.best-prompt-v1/global.json` 或 `project-<工作目录路径摘要>.json`，不写项目、不读旧文件。迁移只按用户指定和确认的选项设置。不支持的偏好给一句可带走的文字，不近似代存。

## 用户主动反馈或要求升级

明确要记录意见时用 `note routes --here` 等，类别限 length、terms、depth、followup、routes、handoff、evidence、other。同类算一次，最多三类，不存原话。仅在新增第三类时提醒可回顾。用户要求升级时，结合可见实例提出最小改动，已有授权就执行。先备份、改版本、用 `size` 检查正文长度，复测原例与失败例。无效就回退。经同意再用 `clear-notes --here` 清意见。不要因类别计数自行改 Skill。
