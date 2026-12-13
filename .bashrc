# Bash 读取命令时将行首的别名替换为定义中的命令，随后把参数传给展开后的命令。
# 在 Bash 终端执行 source ./.bashrc，可让当前会话立即加载下列别名。

# 显示隐藏文件、详细属性和易读大小，并为目录和可执行文件附加类型标记。
alias ll='ls -alhF'

# 用 cd 切换当前 Shell 的工作目录，.. 表示上一级目录。
alias ..='cd ..'

# 显示当前 Git 分支和工作区变更的简明状态。
alias gs='git status --short --branch'

# 紧凑显示最近五次 Git 提交及分支、标签等引用。
alias gl='git log --oneline --decorate -n 5'
