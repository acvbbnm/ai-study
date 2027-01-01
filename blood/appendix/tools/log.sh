#!/bin/sh
# tools/log.sh 판 이름 명령... : 검사와 시험 실행을 모두 적는다 (통과 여부, 걸린 시간)
arm=$1; what=$2; shift 2
root=$(cd "$(dirname "$0")/.." && pwd); s=$(date +%s.%N)
"$@"; rc=$?
printf '%s\t%s\t%s\t%.2f\n' "$arm" "$what" "$rc" "$(echo "$(date +%s.%N) - $s" | bc)" >> "$root/results/runs.tsv"
exit $rc
