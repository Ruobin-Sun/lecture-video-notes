# 工作区与恢复

将脚本目录记为 S，R 为课程根，N 为 R 下实际的同步笔记相对目录，默认 Lecture-Notes。先检查路径、重名、链接、同步冲突和写权限。拒绝穿过目录链接写到其他位置。只在新课程需要时创建 N、00-Index.md、00-Reading-Guide.md、00-Source-Verification.md、00-Verification-Report.md 和 Assets 下的 Sources、Subtitles、Screenshots、Verification、Backups、Checkpoints。阅读指南解释时间依据、证据等级、回看方式。旧结构沿用原名。用户没指定目标且存在多个合理选项时先澄清。

## 操作

推荐 Python 3.10+，Windows 以 python -B -X utf8 调用。下面用引号标示参数位置，路径含空格时保持一个参数。输出是 UTF-8 JSON，重定向只用新文件名，PowerShell 旧版避免 UTF-16。所有文件参数相对 R，只有 record 参数指向独立的 JSON 路径。子命令前可加 --notes "N"。

1. 运行 `python -B -X utf8 "S/state.py" "R" inventory`。这是本地清单，排除依赖、缓存类目录和备份，不代表官方讲次。按官方目录另列顺序、原始 ID、学期、入口、预期工件、完成及待处理阶段。保留 01A、24b、Review Session、Recitation、Bonus Lecture 等字符串，不补号。识别 Extended Notes、个人批注、进度、考试、知识漏洞、配置和原始资料，不输出其私人内容。
2. 对关键受保护文件执行 `state.py "R" protect "文件1" "文件2"`，把输出保存为独立基线 JSON。对拟修订的笔记、索引、矩阵等执行 `state.py "R" backup "N/原笔记.md" "N/原索引.md"`，保存回执。只选实际存在的文件。脚本用 ZIP 逐项复查 SHA-256。失败时不覆盖。写前用 `state.py "R" check "回执路径"` 排查并发修改。写后用 check 对比受保护基线，对拟修订文件则比对备份差异，确保所有批注区、内嵌个人内容及其他未授权段落逐字不变。差异不明时停止写回，单列建议。
3. 每讲及每个阶段生成新记录。复制 assets/checkpoint-template.json 到 N/Assets/Verification 的新文件，填讲次、来源和版本、模式、阶段、字幕统计与哈希、复听范围、已判读帧、事件、未定界例题、疑点、下一步和证据路径。complete 只代表本次任务完成。执行 `state.py "R" save "记录路径" "N/输入.vtt" "N/阶段产物.json"`，替换为全部实际依赖及该讲产物，含笔记、证据和矩阵，不含反复变化的全局索引或断点目录。外部资料在 sources 录授权位置、版本、长度和哈希，恢复时单独复核。先安全保存并检查产物，再提交断点。中断产生的 .part 不作为完成记录。
4. 续做先运行 `state.py "R" resume`，按讲次读最新记录。核对官方目录、工作模式、外部输入指纹、新增文件和远端版本。reuse 仅在这些均未变且无新增任务时跳过。continue 从 next 继续。review-changes 先检查用户修改及丢失工件，回溯同讲上一个有效阶段，只重做受影响的下游。unreadable 非空时核实损坏记录与现存文件，禁止盲目覆盖。整课按清单差集补未开始讲次。
5. 不删除原资料或覆盖历史快照。不重复下载校验有效的媒体。大媒体用用户允许的缓存，容量不足时先保留断点、证据和笔记，再缩小处理窗口。私人材料只在授权范围内使用。
