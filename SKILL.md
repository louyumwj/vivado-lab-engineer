---
name: vivado-lab-engineer
description: "处理 CPU 或 FPGA 实验的 Verilog、testbench、Vivado 2018.3、XSim、XDC、Tcl 工程重建、波形和上板证据。不处理报告排版。"
---

# Vivado 实验工程

## 接手工程

依次看本次任务、AGENTS.md、实验 README、证据索引、Tcl 和仿真入口。记录实验编号、目标器件、板卡、Vivado 版本、设计顶层与仿真顶层、时钟与复位、IP 及初始化文件。区分 src、sim、board、project、results、reports，保留相对路径和原始压缩包。

在 Vivado 安装目录的 bin 下核实 vivado.bat、xvlog.bat、xelab.bat、xsim.bat。其他环境按实际安装位置与版本调整。对新版本示例先用本机帮助核查选项。

## 按任务执行

需要核对波形时使用 `python scripts/sample_vcd.py memory_async.vcd --signal tb_memory.rdata tb_memory.wen --ns 16 36`，信号全名和采样点取自本次 VCD 与测试台。适用于常见 XSim 文本 VCD，每行一个值变化。按纳秒取该时刻所有变化完成后的值，保留未知态，超出最后时间戳或无值返回 1，不据此外推。若同一时刻存在多个仿真调度阶段，回查测试台采样顺序。

- 仅复核时用 Python 3 跑本技能的 `scripts/evidence.py 实验目录/vivado`。读取直属及 results、reports 下的日志、VCD 时基、文件名含 timing 的 RPT。也支持单文件。按来源标为历史记录。脚本只提取常见格式；marker_seen 仍需对照 testbench 的预期检查数、终止条件与错误。区分硬件探测日志和仿真日志。
- 编写 RTL 时按接口表核位宽、符号、地址单位、复位极性与读写延迟。自检覆盖正常、边界和冲突条件。同步存储器按 IP 延迟采样，异步读区分写前和沿后稳定值。用独立预期表核对，明确未覆盖项。
- 要求复跑时先检查脚本读写路径，复制源码、约束、内存文件、仿真脚本及所需 IP 到新工作目录，检查绝对路径是否仍指向原件。实验五 run_async_sim.ps1 即使传 WorkDir 仍回写脚本旁 results，必须在副本运行。按任务仅跑需要的目标。缺 IP 时记录缺项，禁止把行为替代模型结果写成 IP 验证。
- 没有入口时在副本按依赖顺序运行 xvlog.bat，按语言选择 -sv。用 xelab.bat 仿真顶层 -s 快照名 -debug typical，再用 xsim.bat 快照名 -tclbatch 仿真脚本。逐步查退出码、错误行和终止标记。Tcl 先 open_vcd、log_vcd 选择实际对象，再 run all（有结束条件时）或限时运行，最后 close_vcd、quit。保留日志与波形。按 VCD 的 timescale 换算时间，重绘图标数据源和单位。
- 需要重建时检查 Tcl 是否有强制覆盖、指定工程名、器件与 IP 版本。对照 XDC 端口、板卡表、IOSTANDARD 和时钟，再查 DRC、利用率及实现后时序。核对主时钟、派生时钟、no_clock、输入输出延迟、未约束端点及 WNS/TNS、WHS/THS。查清根时钟与分频关系再提修改，不凭正裕量宣称全设计收敛。
- 上板任务按授权及设备身份核对目标、位流和本次操作。照片按编号整理输入、期望、可见值和差异，保留原图；单独标注额外操作和照片不可见项。位流、下载记录、实拍和 RTL 推导分开记录。

交付工程时用新路径验证可打开性。给出目标、入口、证据文件、结论和未验证项。

## 脚本索引

- [evidence.py](scripts/evidence.py)
- [sample_vcd.py](scripts/sample_vcd.py)
