#!/bin/zsh
cd "${0:A:h}"
python3 scripts/watch-japanese.py --dev --open
result=$?
if [ "$result" -ne 0 ]; then
  printf '\n启动失败，请查看上面的提示。按回车关闭。\n'
  read -r
fi
exit "$result"
