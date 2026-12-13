# 人形机器人作业 1.2

`作业1.2.pdf` 记录 Bash 别名配置、仿真器避障逻辑、终端与 Qt 运行截图以及 Git 提交状态。`logs/` 保留运行文本，`screenshots/` 保留原始截图。

## 终端优化

在本目录打开 Bash，加载带注释的 `.bashrc` 并检查别名。

```bash
source ./.bashrc
alias ll .. gs gl
```

| 别名 | 命令 | 用途 |
| --- | --- | --- |
| `ll` | `ls -alhF` | 详细列出文件、隐藏项和大小 |
| `..` | `cd ..` | 返回上一级目录 |
| `gs` | `git status --short --branch` | 查看分支和变更 |
| `gl` | `git log --oneline --decorate -n 5` | 查看最近五条提交 |

作业中的 `.bashrc` 可直接加载。当前运行环境对个人 `~/.bashrc` 只读，本次用项目内的版本验证。

## 运行避障仿真

终端版使用 Python 3 标准库。图形版使用 PyQt5，Ubuntu 桌面上可通过 `sudo apt install python3-pyqt5` 安装依赖。

```bash
python3 simulator.py --seed 42 --obstacle-pos 10
python3 qt_simulator.py --seed 42 --obstacle-pos 10
```

图形版启动后点击「开始」，可观察机器人和障碍物标记、位置、电量与实时日志。障碍物默认在 10 m，也可用 `--obstacle-pos` 指定其他位置。程序在移动前检查当前点到拟到达点的线段是否触及障碍物。触及时记录警告并停机，本步位置、电量和步数维持在停车点。使用 `--no-obstacle` 可运行低电量停机情形。

种子为 42 时，完成第 6 步后位置为 8.92 m、电量为 130.0%。拟执行第 7 步时检测到 10 m 障碍物，自动停止。

## Git

项目使用独立的 `main` 分支。本地源码和实验记录均已提交。报告与 `logs/git_terminal.txt` 记录版本控制验证情况。
