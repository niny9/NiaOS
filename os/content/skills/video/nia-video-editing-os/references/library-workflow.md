# 从素材库进入剪辑与个人偏好

## 实际入口

在技能目录运行 `python3 scripts/run.py`，或在仓库运行 `PYTHONPATH=src python3 -m nia_os.video`。以下用前者。`--workspace` 是素材根目录，不是仓库目录。公共目录仅存来源、分析和相对路径；真实媒体留在本机。机器更换后先恢复素材目录，检索会报告缺失，不会将其冒充可用。

```sh
python3 scripts/run.py library-search --scene 工作 --line vlog --usable --workspace /素材根目录
python3 scripts/run.py library-search --scene 运动 --kind recipe
python3 scripts/run.py library-gallery /输出/剪辑素材库 --workspace /素材根目录
```

画廊可筛选场景、生活/专业内容、素材类别；本地视频与声音可播放。五条完整参考提供首中尾分镜板。本人评分初始为空，选具体场景后填写 1–5 分和原因，导出 JSON。评分值不会由程序补全。

```sh
python3 scripts/run.py --db /个人数据/偏好.sqlite3 library-ratings /下载/nia-library-ratings.json
python3 scripts/run.py --db /个人数据/偏好.sqlite3 library-search --line vlog --scene 工作 --kind example
```

评分绑定条目内容指纹、内容线与场景。相同条件检索时显式评分靠前，未知保持未知。换了素材、标题或场景的版本需重新评分；专业评分不会用于生活号。重复导入更新同一评分，整批有错误则不写入。浏览器只暂存本机填写内容，导入后才进入工作流数据库。这里记录个人偏好；真实观看、收藏、关注和发布数据继续走 `import-metrics`，不从好感分推断流量或商业收益。

## 本人素材入库

为每个真实文件准备一份登记 JSON。例如：

```json
{
  "id":"nia-work-20261118-take01",
  "title":"工位侧面，专注到放松",
  "kind":"footage",
  "line":"vlog",
  "scenes":["工作","独处"],
  "source":"本人相机卡 2026-11-18 take01",
  "permission":"本人拍摄，允许用于本次生活 Vlog",
  "reuse":"original",
  "local_file":"2026-11-18/工作/take01.mov"
}
```

```sh
python3 scripts/run.py library-ingest /登记/take01.json --catalog /个人数据/素材目录.json --workspace /素材根目录
```

`reuse` 支持 original、authorized、licensed，使用条件由提供素材的人记录。入库读取完整文件并解码，核对时长、尺寸、媒体类型和哈希；只有头部信息完整但实际下载截断的 MP3 也会失败。现有 ID 不被静默替换。个人目录放在个人数据位置，避免将家庭或工作画面路径意外提交到公共代码库。批量素材可以逐文件登记，分类标签与镜头理由由观看后确认，当前没有假设已经实现视觉自动理解。

## 选段到可编辑成片

从检索结果挑选实际存在的条目，时间基于原素材，选择文件的样例如下。目录自带三份完整的工作节奏选段，见 [work-selections.json](work-selections.json)。

```json
{
  "schema":"nia-library-selection/v1", "line":"vlog",
  "channel":"xiaohongshu", "fps":25, "size":[960,540],
  "vlog_style":"vlog_observe",
  "shots":[
    {"id":"source-5082032","in":23,"out":36,"reason":"前倾到靠回椅背的姿态变化完整发生","natural_audio":false},
    {"id":"source-5082032","in":51,"out":56,"reason":"回到同一个人，保留靠坐继续工作的状态","natural_audio":false}
  ],
  "sound":[]
}
```

```sh
python3 scripts/run.py library-prepare /选段/工作.json /制作/工作-inbox --workspace /素材根目录
python3 scripts/run.py run /制作/工作-inbox /成片/工作-v1 --cache /缓存
python3 scripts/run.py chatcut-assets /成片/工作-v1
```

准备时核对角色、内容线、来源使用条件、哈希、画面与声音范围；全部成功后生成输入目录。原文件复制到独立输入夹，保留 `credits.json`、选择记录和标准 `brief.json`。参考作品、练习成片和编辑器模板不充当本人的原片；它们在检索里保留各自角色。声音可加 `{id,in,at,duration,gain_db}`，按独立时间放置；参考视频中测得的音量变化不等于已知其音乐节拍。

`run` 沿用现有 FFmpeg 成片 QA、LosslessCut CSV 和 ChatCut 原素材交接。画面/声音导出检查通过仍需看成片，检查人物关系、完整动作、取景和声音是否合理。选段记录当前针对生活 Vlog；专业口播、录屏与 HTML 仍走独立的标准输入，不把生活素材自动塞进专业讲解。

## 验收依据与边界

本次对五条指定小红书的完整文件做全帧率场景候选检测，在开头、中段、结尾抽帧核对，共 15 组分镜板。可核验时段见 [reference-analysis.json](reference-analysis.json)。全片音频已解码并计算能量，但尚未听辨语义、BGM 和音效；不能据此宣称逐刀听审完成。韩系长 Vlog 保留公开分镜证据；Arin 原片请求返回 403，未扩张为完整分析。

六组候选剪法均提供镜头组织、声音试剪建议和 Nia 适配判断。静态关键帧变化、白闪与尾卡可能被算法分成多段，因此候选段数和中位数仅供定位，不当作博主精确切镜统计。库中的工作、穿搭、运动与散步片为公开授权训练素材；本人原片和本人选择仍待补充。

36 项回归覆盖原有编辑/分发与新增的文件替换、路径越界、参考隔离、错内容线、截断下载、选段越界、评分整批回滚和过期指纹。三条工作节奏试剪及同版配乐试放通过实际 FFmpeg 导出 QA；测试评分只在临时数据库中产生，不写作本人意见。画廊已实测筛选、视频/音频播放、分镜载入、手机布局，以及评分导出→临时数据库导入→同场景排序。质量评测中的美感、受众理解和对本人的适合程度仍待真实评分，未声称通过专业剪辑质量评测集。
