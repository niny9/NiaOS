# 日常 Vlog 的选片、声音和验收

## 从一条原片开始

1. 收到 Vlog 原片后，在素材夹 brief.json 中写入 `{"mode":"vlog"}`，用正常的 run 入口运行。系统扫描原片，为每条生成带源时间的六个采样帧和 review.json。长素材需回看候选动作的前后几秒，确认起点、重音和收尾。参考作品放 reference/，或在 roles 中标明 reference。
2. 用一句话说清这一段里谁在做什么、发生了什么变化。挑一条能看见这种变化的主镜头。标出值得切走的瞬间和必须留下的反应。列出能接它的环境、手部、物件、视线或反打镜头。原片欠缺的反应写进补拍建议。公开授权素材可以用于明确标出的练习片。个人成片优先用 Nia 自己的原片。
3. 把选段写进 shots。每个源文件登记 origin（自摄或来源）、permission（自有或授权）。in / out 是该条原片的秒数。focus_x 控制竖裁时横向取景，0 为最左，1 为最右。片中人物移动时检查头尾帧。默认保留源音，可逐段设置 natural_audio 为 false。另录环境声用 sound 编排，in 为录音源秒数，at 为成片秒数，duration 为持续秒数。J-cut 让下一段的声音先于画面进入，L-cut 让上一段的声音延续。听动作决定是否需要错开，不必在每个剪点都用。
4. 有多种剪法时把每版的 shots 与 sound 放在 vlog_edits 对应项。vlog_portrait 围绕人物及反应组织，vlog_process 围绕物件的状态变化组织，vlog_observe 让一个动作或情绪在同一机位展开。对已经选好的方案，auto 读取同渠道本人评分；同分按方案顺序，未评分的比较基线为 3。出现分歧时应看源时间与动作是否合适。本人评分和算法检查分别记录。本人没打过的分数保持未知。
5. 对照 qa.json 和成片观看首尾、主体位置、动作衔接及声音。安装可选依赖 `scenedetect[opencv]>=0.6.7,<0.7` 后会实测成片剪点，差异留给编辑复核。每条原片独立导出 LosslessCut 选段 CSV，时间使用原片的时钟。Vlog 的导出物为 MP4、选段和时间线 JSON。用 `chatcut-assets CUT` 取得 Vlog 的逐镜原片、取景和独立声音清单，注册素材后用 `chatcut CUT ids.json PROJECT TIMELINE` 交给 ChatCut。云端最终导出继续检查构图、字幕与声音。

最小输入范例。此处时长仅说明字段，对真实素材重新定点。

```json
{
  "mode": "vlog", "channel": "xiaohongshu",
  "sources": {"counter.mov": {"origin": "Nia 自摄", "permission": "自有"}},
  "shots": [{"file": "counter.mov", "in": 1.2, "out": 4.4,
             "focus_x": 0.46, "reason": "她把杯子推过台面，留到手指松开。"}]
}
```

完整三版选段和来源见 [咖啡馆示例](cafe-brief.json)。按来源获取素材并以清单中的文件名放入素材夹，把清单命名为 brief.json。示例声音为 Freesound 的 MP3 预览版。源录音从 0 秒起算。每版使用新的输出目录。反馈按渠道分别登记。Instagram 视频可用后台同一范围的 saved_count、total_views_count 计算每次观看的收藏数，须对齐自然流量、投流和跨平台统计口径。[Meta 字段定义](https://developers.facebook.com/docs/instagram-platform/reference/instagram-media/v21.0/)

```sh
python3 scripts/run.py --db feedback.sqlite3 run inbox people-cut --cache cache --strategy vlog_portrait
python3 scripts/run.py --db feedback.sqlite3 run inbox coffee-cut --cache cache --strategy vlog_process
python3 scripts/run.py --db feedback.sqlite3 run inbox one-take --cache cache --strategy vlog_observe
```

## 三位指定创作者的作品

2026-11-14 查看。下列时间只对应所列作品。Instagram 轮播按张记录，YouTube 官方分镜预览约每五秒采样，仅能定位一段画面的内容。

| 创作者与作品 | 可观察的编排 | 本轮应用 |
| --- | --- | --- |
| Arin，김아린，@arinkimarin。[假期日常 Vlog](https://www.youtube.com/watch?v=CiyMBczCAww) | 开头约 0–15 秒有镜中试衣与穿同件外套出门；约 20 秒俯看餐盘，随后画面回到她本人拿叉子、尝第一口。她的旧 IG 原帖当前无可查看的画面。 | 物件需要交代谁在使用它。咖啡师和顾客先出现，豆子、器具出现后再回到正在工作的人。 |
| Seoyeon，本次按 남서연，@_sxxyeon_ 核对。[生日 Reel](https://www.instagram.com/reel/De13ofcPs56/) · [镰仓 Vlog](https://www.youtube.com/watch?v=gsFHC01cpzc) | Reel 长 10.94 秒，人物在烛火后方，约 6.5–7.5 秒附近可见小照片叠入，末尾吹烛后变暗。同机位里的烛火、脸和叠图承担了变化。Vlog 开头的分镜则从本人饮用切到举瓶、瓶身靠近镜头。 | 观察版让咖啡师从手上忙碌到抬头自然展开。人物没有旧照或纪念日情境时无需套叠图。 |
| Doyeong，도영도영이，@doyeong__2。[京都咖啡馆 IG 轮播](https://www.instagram.com/p/DfMmUlNE9ND/) · [搬家后日常 Vlog](https://www.youtube.com/watch?v=2MNgltryAIs) | 京都组图前两张是人物侧脸和匙子，第 3 张拉开交代桌边人物，第 4 张单看杯碟，第 7 张回桌面的茶，第 8 张是窗边。搬家 Vlog 开头两分钟也能看到房间、台盆手部、产品靠近脸等不同景别。 | 将同一桌边的动作分给人物、手和杯。竖裁检查杯沿，结束时留到手离开。 |

千万粉丝量级另作核对。Jisoo（@sooyaaa__）公开账号快照约 7,983 万。她的 14 张组图前八张中，第 2–3 张展示全身，第 4 张保留地面和姿态，第 5–6 张收紧到脸和手。同一个人物与造型通过景别改变重心。此帖是拍摄造型组图，时间节奏以指定创作者的视频为准。Seoyeon 和 Doyeong 的账号快照分别约 51.5 万和 26.9 万。Arin 粉丝数未核实。[Jisoo 原帖](https://www.instagram.com/p/DflrKdiCaQ7/)

## 开源工具与实拍验收

| 项目 | GitHub stars，2026-11-14 查 | 实际使用 |
| --- | ---: | --- |
| [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | 5,448 | 使用 0.6.7.1 的 AdaptiveDetector 读导出片，实测硬切帧与时间线对齐。Seoyeon 的变暗也会触发检测，因此检测器仅提示需要回看之处。 |
| [Auto-Editor](https://github.com/WyattBlue/auto-editor) | 5,879 | 用 29.3.1 对工序版的实拍粗剪做音量对照。阈值 0.04、前余量 0.3 秒、后余量 1.5 秒，返回完整 444 帧为一个保留区间。音量本身无法挑出压粉或递杯的出点，Vlog 保留独立声画时间线。 |
| [LosslessCut](https://github.com/mifi/lossless-cut) | 46,021 | 参照上游的三列选段格式，每个原片独立记录开始秒、结束秒、选段理由。本次写出并复核 CSV，未启动桌面应用复导。 |

同组授权实拍做了三版，输出 720×1280、25 fps。人物版 19.08 秒，8 个镜头；工序版 17.76 秒，7 个镜头；观察版 12.96 秒，1 个连续镜头。PySceneDetect 实测分别为 7、6、0 处硬切，均与定剪帧相符。全部成片通过完整解码、帧数、黑屏、音轨和尺寸检查。仅凭以上检查无法评价观众留存、Nia 本人偏好或声音听感。参考作品画面仅用于研究。

画面由 cottonbro studio 拍摄，按 Pexels License 使用和竖裁，各条原片链接见示例清单。声音为 iainmccurdy 的《Coffee Bubbling, Milk Frothing, Steam Releasing.wav》，取用片段、调整增益、淡入淡出并重新混合。录音另行采集。[画面许可](https://www.pexels.com/license/) · [录音原作](https://freesound.org/people/iainmccurdy/sounds/575935/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
