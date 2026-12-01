#!/bin/bash
# Claude Code status line: model, directory, git branch, context used, 5h limit.
input=$(cat)
model=$(jq -r '.model.display_name // "?"' <<<"$input")
dir=$(jq -r '.workspace.current_dir // .cwd // ""' <<<"$input")
pct=$(jq -r '.context_window.used_percentage // 0' <<<"$input" | cut -d. -f1)
five=$(jq -r '.rate_limits.five_hour.used_percentage // empty' <<<"$input" | cut -d. -f1)
branch=$(git -C "$dir" branch --show-current 2>/dev/null)

width=10
filled=$((pct * width / 100))
bar=""
for ((i = 0; i < width; i++)); do
  if [ "$i" -lt "$filled" ]; then bar+="▓"; else bar+="░"; fi
done

line="[$model] ${dir##*/}"
[ -n "$branch" ] && line+=" ($branch)"
line+="  $bar ${pct}% ctx"
[ -n "$five" ] && line+="  ·  5h ${five}%"
echo "$line"
