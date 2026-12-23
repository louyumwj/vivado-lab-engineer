# Vivado 实验工程

核查 FPGA 仿真日志、VCD 波形与时序约束。这是一个可独立安装的 Codex Skill。

## 使用示例

> $vivado-lab-engineer 对照测试平台检查仿真日志和波形，标出首个异常时刻及对应信号。

请附上待检查的文件或路径。具体输入格式和结果判读见 [操作说明](SKILL.md)。

## 安装

在 PowerShell 中运行以下命令。若目标目录已有内容，Git 会停止克隆，保留已有文件。

~~~powershell
git clone https://github.com/louyumwj/vivado-lab-engineer.git "$HOME/.codex/skills/vivado-lab-engineer"
~~~

新开 Codex 对话后，用 `$vivado-lab-engineer` 调用。无需安装其他技能。

## 本地脚本

在仓库根目录用 Python 3 查看参数。脚本仅使用标准库。

~~~shell
python scripts/evidence.py --help
python scripts/sample_vcd.py --help
~~~
