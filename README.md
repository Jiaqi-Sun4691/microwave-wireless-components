# 微波通信器件：制造与仿真交付

小组：**姜力维、孙佳琦、王玉衡、康群昕**。

本项目包含 1 GHz / 2.45 GHz Wilkinson 功分器、1.45 GHz 分支线耦合器，以及姜力维提供的 2.45 GHz 贴片天线参考版。前三款完成名义参数下的 HFSS 仿真与制造文件核对；天线引用原仓库数据。

**2026-12-14 状态更新：已收到 PCB 制作、焊接后效果不佳的反馈，尚未获得可定位原因的实测数据。REV1 不是经过实物验收的生产定版。** 原模型的 1.6 mm 是纯介质厚度，下单页面的 1.6 mm 是成品板厚；实际板料、介质厚度及加工参数尚未与模型逐项确认。请先看 [嘉立创加工参数核查与待确认项](docs/嘉立创加工参数核查_2026-12-14.txt)，不要仅把介质厚度改成 1.53 mm 就据此重新下单。原制造 ZIP、HFSS 模型和仿真结果保留用于追溯，尚未发布实物问题的修正版。

**目前优先排查 1.45 GHz 分支线耦合器。** 已完成 h=1.53 mm 的厚度对照：在原模型其余假设不变时，1.45 GHz 仍通过课程指标，反射最低点由 1.450 GHz 移到约 1.436 GHz。见 [排查结论与原始数据](diagnostics/2026-12-14_branchline/排查结论与文件说明.txt)、[对比曲线](diagnostics/2026-12-14_branchline/sensitivity.png) 和 [实测接线表](diagnostics/2026-12-14_branchline/实测接线与排查.txt)。这组结果尚不能确定实物故障原因。

## 发给组员的统一入口

**分享当前仓库链接即可。下单、焊接、仿真复核和报告参考资料都能从本页找到。**

需要继续修改或完善时，先看 [接手与改进说明](docs/接手与改进说明.txt)。工程和脚本均已提供，说明中包含修改 HFSS 后同步 PCB、重新验收和更新版本的步骤。

[下载全部项目文件（ZIP）](https://github.com/Jiaqi-Sun4691/microwave-wireless-components/archive/refs/heads/main.zip)。下载后先解压；GitHub 单个文件页面也可点 Download raw file 下载。

| 需要做什么 | 从哪里开始 |
|---|---|
| PCB 下单与焊接 | [中文操作指南](docs/PCB下单与焊接指南.pdf)，下方四款 Gerber 表格 |
| 查看板子、姓名和 Logo | [1 GHz 功分器](fabrication/01_Wilkinson_1GHz/01_Wilkinson_1GHz_Top.png)、[2.45 GHz 功分器](fabrication/02_Wilkinson_2p45GHz/02_Wilkinson_2p45GHz_Top.png)、[耦合器](fabrication/03_Branchline_1p45GHz/03_Branchline_1p45GHz_Top.png)、[天线](fabrication/04_Patch_2p45GHz_Reference/04_Patch_2p45GHz_Reference_Top.png) |
| 打开工程、查看原始数据 | [三款 HFSS 工程与 CSV / Touchstone](simulation)、[天线参考工程](reference/antenna)、各制造目录中的嘉立创离线工程 |
| 写报告、准备答辩 | [三款仿真验收摘要](docs/三款器件仿真验收摘要.pdf)、[朋友的天线原始报告](reference/antenna/original_materials/微带天线报告.docx)、[课程要求清单](docs/课程要求与验收清单.txt) |
| 测量并记录真实结果 | [VNA 实测记录模板](docs/VNA实测记录模板.txt) |
| 重建或复核项目 | [重建说明与复核工具](scripts)、[天线原始练习资料说明](reference/antenna/original_materials/资料说明.txt) |

## REV1 制造文件归档

下表及 [PCB 下单与焊接指南](docs/PCB下单与焊接指南.pdf) 记录原 REV1 交付内容；PDF 尚未合入本次加工参数核查，重新制造前须先解决上方说明中的待确认项。下表每行是一款板，对应独立制造 ZIP。

| 器件 | 板尺寸（mm） | 一套功能用量 | 下单 ZIP |
|---|---|---|---|
| WILKINSON 1.00GHz | 61.921 × 33.458 | 1 块 | [Gerber](fabrication/01_Wilkinson_1GHz/01_Wilkinson_1GHz_Gerber.zip) |
| WILKINSON 2.45GHz | 47.147 × 30.000 | 1 块 | [Gerber](fabrication/02_Wilkinson_2p45GHz/02_Wilkinson_2p45GHz_Gerber.zip) |
| BRANCHLINE 1.45GHz | 60.000 × 50.000 | 1 块 | [Gerber](fabrication/03_Branchline_1p45GHz/03_Branchline_1p45GHz_Gerber.zip) |
| 贴片天线 2.45 GHz | 60 × 55 | 收发各 1 块 | [Gerber](fabrication/04_Patch_2p45GHz_Reference/04_Patch_2p45GHz_Reference_Gerber.zip) |

功能用量不代表工厂起订量。各款按平台起订要求选择数量；一套电路共需 12 个 SMA 和 2 个 100 Ω 电阻。

REV1 原下单说明：双面 FR4、成品板厚 1.6 mm、外层铜厚 1 oz，顶层白色丝印，上下整板阻焊开窗；铜到板边 0.25 mm；无铅喷锡。该说明未锁定具体板料，也未确认成品板厚对应的纯介质厚度和表面处理对模型的影响，不能作为实物达标保证。重新设计时须记录实际工艺并重新校核。原图尺寸不得缩放、自动补铜或改线宽。

## 仿真验收

可直接阅读 [三款器件仿真验收摘要](docs/三款器件仿真验收摘要.pdf)，含每款性能、频偏及收敛曲线。

下表为含板上 SMA 焊盘、过渡段及接地柱近似的最终 HFSS 制作模型。FR4 εr = 4.4、tanδ = 0.02，介质厚 1.6 mm、铜厚 35 μm，端口参考阻抗 50 Ω。连接器本体、焊锡及电阻封装寄生未建模；实物板材和加工公差仍须通过 VNA 测量验证。

| 器件 | S11（dB） | S21 / S31（dB） | 隔离（dB） | 幅差（dB） | 相差（°） | 同时达标带宽（MHz） |
|---|---:|---:|---:|---:|---:|---:|
| WILKINSON 1.00GHz | -28.85 | -3.29 / -3.29 | -28.95 | 0.0018 | -0.007 | 339.2 |
| WILKINSON 2.45GHz | -26.71 | -3.49 / -3.49 | -27.27 | 0.0028 | 0.023 | 864.6 |
| BRANCHLINE 1.45GHz | -29.75 | -3.49 / -3.50 | -37.44 | 0.0146 | 89.545 | 162.5 |

功分器隔离指 S32，耦合器指 S41。相差为 wrap(arg S21 − arg S31)；耦合器与 ±90° 的距离按课程阈值判断。带宽取所有指标同时通过的连续交集，边界由密集扫频数据插值估计。

自适应收敛要求 ΔS ≤ 0.005 且连续两次满足；名义频点用 LastAdaptive 数据与扫频结果交叉核对。原始数值、频偏和收敛证据见 [验收记录](docs/simulation_acceptance.json)。天线来源报告 S11(2.45 GHz) = −17.47 dB，−10 dB 带宽约 76.16 MHz，本次未重新求解天线。

## 每款板的文件

`fabrication/01–04`：各款独立制造 ZIP、Gerber 层文件、钻孔、顶视图和说明；三款新增板还附嘉立创离线工程。Gerber 使用独立解析器回读并与 HFSS 建模几何比较，钻孔数量/尺寸核对。EPRJ 检查过数据库结构，但未在嘉立创界面完成往返导出验证，**下单以 Gerber ZIP 为准**。

`simulation`：前三款最终 HFSS 工程、S 参数 CSV/Touchstone、中心频点直接求解结果、收敛记录与曲线图。不包含庞大的场求解缓存，查看场分布需要重新求解。

`scripts`：HFSS 重建脚本。请复制到新的空目录后用 HFSS 2018.2 的 Tools → Run Script 执行，脚本在所在目录写工程与结果。

`reference/antenna`：朋友的原始天线参考版工程、数据和 Gerber。制造目录里的天线仅增加频率、端口和 Logo 丝印，其余铜、阻焊、板框与钻孔逐字节保持原始版本。

`docs`：下单指南、板级清单、验收记录和 SHA-256 校验值。

## 丝印与来源

四位姓名、板名、频率、端口、版本及电阻标注均已安排。两枚 Logo 采用南科大与电子系徽标的主体图形，做单色 PCB 丝印适配；完整圆徽的外围细字因小板印刷限制没有保留。

- [朋友的天线仓库](https://github.com/JaredJiangliwei/microwave-patch-antenna-2450)，归档提交 `0c1f81f220b46f6296695e5c16611628a2f2ce30`。
- [南方科技大学学校标识](https://www.sustech.edu.cn/zh/school_logo.html)。
- [电子与电气工程系品牌文化](https://eee.sustech.edu.cn/about/vi/cid/49.html?lang=zh-cn)。
- [工厂 Gerber 文件准备说明](https://jlcpcb.com/help/article/gerber-files-preparation)。
- [工厂加工能力](https://jlcpcb.com/capabilities/pcb-capabilities)。

学校及院系标识的权利归相应权利人所有；来源天线文件保留原作者归属。本仓库未为这些第三方材料另行声明开源许可。
