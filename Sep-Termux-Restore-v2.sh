#!/data/data/com.termux/files/usr/bin/bash

# Sep Termux Restore — Animated / Demo-ready
set -u

BACKUP_DIR="${1:-$HOME/storage/shared/Termux-Backup}"
DEMO=0
[[ "${1:-}" == "--demo" ]] && DEMO=1
[[ $DEMO == 1 ]] && BACKUP_DIR="$HOME/storage/shared/Termux-Backup"

RESET='\033[0m'
BOLD='\033[1m'
CYAN='\033[36m'
GREEN='\033[32m'
YELLOW='\033[33m'
RED='\033[31m'
DIM='\033[2m'

width(){
  local s
  s=$( { stty size </dev/tty; } 2>/dev/null )
  s=${s##* }
  [[ $s =~ ^[1-9][0-9]*$ ]] || s=${COLUMNS:-50}
  echo "$s"
}

hide_cursor(){ printf '\033[?25l'; }
show_cursor(){ printf '\033[?7h\033[?25h'; }
trap show_cursor EXIT
trap 'exit 130' INT TERM

banner(){
  clear 2>/dev/null || true
  local cols i c blocks='' free last='not found' prev='-' count='-' arc="$BACKUP_DIR/termux-home.tar.gz"
  cols=$(width)
  size(){ du -sh "$1" 2>/dev/null | cut -f1; }
  free=$(df -h "$HOME" 2>/dev/null | awk 'NR==2{print $4}')
  [[ -f $arc ]] && last=$(date -r "$arc" '+%d %b %H:%M')
  [[ -f $arc ]] && prev=$(size "$BACKUP_DIR")
  [[ -f $BACKUP_DIR/packages-clean.txt ]] && count=$(wc -l < "$BACKUP_DIR/packages-clean.txt")
  local B='\033[34m' G='\033[32m'
  row(){
    local icon
    case $2 in # Nerd Font glyphs
      Pkgs) icon=$'\xef\x86\xb2';; HOME|HOME.gz) icon=$'\xef\x80\x95';;
      PREFIX) icon=$'\xef\x82\xad';; Free) icon=$'\xef\x82\xa0';;
      Last) icon=$'\xef\x80\x97';; Made) icon=$'\xef\x81\xb3';;
      Size|'Old size') icon=$'\xef\x87\x80';; Checksum) icon=$'\xef\x80\xa3';;
      *) icon=$'\xef\x81\xbb';;
    esac
    printf '%b%s  %-9s%b➜  %s' "$1" "$icon" "$2" "$RESET" "${3:0:16}"
  }
  for c in 31 32 33 34 35 36 37; do blocks+="\033[${c}m███"; done
  local panel=(
    "╭──────────── restore ─────────────╮"
    "$(row "$B" "Made" "$last")"
    "$(row "$B" "Size" "$prev")"
    "$(row "$B" "Pkgs" "$count")"
    "$(row "$G" "HOME.gz" "$([[ -f $arc ]] && size "$arc" || echo -)")"
    "$(row "$G" "Checksum" "$([[ -f $BACKUP_DIR/SHA256SUMS.txt ]] && echo present || echo missing)")"
    "$(row "$G" "Free" "$free")"
    "$(row "$G" "From" "${BACKUP_DIR##*/}")"
    "╰──────────────────────────────────╯"
    "$(printf '%b' "$blocks$RESET")"
  )
  local art
  mapfile -t art <<'TUX'
⠀⠀⠀⠀⠀⠀⠀⠀⢠⣾⣿⣿⣿⣿⣷⣄⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⣿⣿⡆⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⣿⣭⡽⠿⢡⣤⢻⣿⡇⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⠽⠿⣍⣽⣾⣿⣷⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⢀⣿⡻⣿⣟⣛⠫⢿⣿⣿⡆⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⢀⡼⠋⠈⠒⠒⠀⠀⠀⢹⣿⣿⣆⡀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⣴⣿⠇⠀⠀⠀⠀⠀⠀⠀⠈⢻⣿⣿⣿⡄⠀⠀⠀
⠀⠀⠀⠀⢠⣿⡟⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢿⣿⣿⣷⡀⠀⠀
⠀⠀⠀⢠⣾⡟⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⣿⣿⣇⠀⠀
⠀⠀⠀⣿⠿⣇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣸⣿⣿⣿⡗⠀⠀
⢠⠤⠴⠵⠿⡾⢷⣤⡀⠀⠀⠀⠀⠀⠀⠀⣿⢾⣿⣿⢿⡧⠀⠀
⢸⡟⡟⠓⠒⠚⢟⣻⡿⠀⠀⠀⠀⠀⠀⣠⣿⢒⠒⠒⠓⠳⠂⣄
⣼⣜⣛⣛⡻⠿⠿⢟⣦⣤⣤⣤⣤⣴⣾⣿⣿⡻⣛⣻⣿⣿⠛⠋
⠈⠉⠉⠿⠟⢛⣿⣿⡟⠉⠉⠉⠉⠉⠙⠟⣿⣿⣿⠟⠉⠀⠀⠀
TUX
  printf '\n'
  if ((cols>=64)); then
    for i in {0..13}; do
      c=''; ((i>=2 && i<12)) && c=${panel[i-2]}
      printf ' %b%s%b  %s\n' "$BOLD" "${art[i]}" "$RESET" "$c"
    done
  else
    for i in {0..13}; do printf '  %b%s%b\n' "$BOLD" "${art[i]}" "$RESET"; done
    printf '\n'
    for i in {0..9}; do printf '  %s\n' "${panel[i]}"; done
  fi
  printf '\n'
}

SPIN=(⠋ ⠙ ⠹ ⠸ ⠼ ⠴ ⠦ ⠧ ⠇ ⠏)

spinner(){
  local msg="$1" frames="${2:-18}" i
  for ((i=0;i<frames;i++)); do
    printf '\r\033[K  %b%s%b %s' "$CYAN" "${SPIN[i%10]}" "$RESET" "$msg"
    sleep 0.08
  done
  printf '\r\033[K  %b✓%b %s\n' "$GREEN" "$RESET" "$msg"
}

# Run a real command with a spinner until it finishes
run(){
  local msg="$1" i=0 pid rc; shift
  "$@" >/dev/null &
  pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    printf '\r\033[K  %b%s%b %s' "$CYAN" "${SPIN[i++%10]}" "$RESET" "$msg"
    sleep 0.08
  done
  wait "$pid"; rc=$?
  if ((rc==0)); then printf '\r\033[K  %b✓%b %s\n' "$GREEN" "$RESET" "$msg"
  else printf '\r\033[K  %b✗%b %s\n' "$RED" "$RESET" "$msg"; fi
  return $rc
}

now(){ local t=${EPOCHREALTIME//[!0-9]/}; echo "$t"; }
mb(){ printf '%d.%d' $(($1/1000000)) $(($1%1000000/100000)); }

# pip-style bar: draw DONE_BYTES TOTAL_BYTES START_US
draw(){
  local cur=$1 total=$2 us w i fill a='' cols speed eta extra=''
  us=$(( $(now) - $3 )); ((us>0)) || us=1
  speed=$((cur*1000000/us))
  eta=$(( speed>0 ? (total-cur)/speed : 0 ))
  cols=$(width)
  local nums t spd
  nums="$(mb $cur)/$(mb $total) MB"
  spd=" $(mb $speed) MB/s"
  printf -v t '%d:%02d:%02d' $((eta/3600)) $((eta%3600/60)) $((eta%60))
  # Fixed widths so the bar never changes size or wraps mid-run
  local tot; tot=$(mb $total)
  printf -v nums '%*s/%s MB' ${#tot} "$(mb $cur)" "$tot"
  ((speed>999900000)) && speed=999900000
  printf -v spd ' %5s MB/s' "$(mb $speed)"
  w=$((cols - ${#nums} - ${#spd} - ${#t} - 11))
  if ((w<10)); then w=$((w+${#spd})); spd=''; fi
  ((w>34)) && w=34; ((w<4)) && w=4
  fill=$((cur*w/total))
  for ((i=0;i<w;i++)); do
    if ((i<fill)); then # bright green fading to pale mint
      a+="\033[38;2;$((170*i/w));$((200+40*i/w));$((60+150*i/w))m█"
    else a+="\033[38;5;238m█"; fi
  done
  local head='\033[38;5;238m' tail='\033[38;5;238m'
  ((fill>0)) && head='\033[38;2;0;200;60m'
  ((fill>=w)) && tail='\033[38;2;166;236;206m'
  [[ -n $spd ]] && extra="${RED}${spd}${RESET}"
  printf '\033[?7l\r\033[K  %b◖%b%b◗%b %b%s%b%b eta %b%s%b\033[?7h' \
    "$head" "$a" "$tail" "$RESET" "$GREEN" "$nums" "$RESET" "$extra" "$CYAN" "$t" "$RESET"
}

progress(){
  local label="$1" total=48000000 i start
  printf '  %s\n' "$label"
  start=$(now)
  for ((i=1;i<=60;i++)); do sleep 0.04; draw $((total*i/60)) $total "$start"; done
  printf '\n'
}

# Reads tar checkpoints (one per 512 KB); other messages pass through
meter(){
  local total=$1 done_b=0 start line
  ((total>0)) || total=1
  start=$(now)
  while IFS= read -r line; do
    if [[ $line == *': #' ]]; then
      done_b=$((done_b+522240)); ((done_b>total)) && done_b=$total
      draw "$done_b" "$total" "$start"
    else
      printf '\n%s\n' "$line" >&2
    fi
  done
  draw "$total" "$total" "$start"; printf '\n'
}

step(){ printf "\n  ${GREEN}➜${RESET}  ${BOLD}%s${RESET}\n" "$1"; }
fail(){ printf "\n  ${RED}✗${RESET} %s\n" "$1"; exit 1; }

demo(){
  banner
  hide_cursor
  printf "  ${YELLOW}DEMO MODE${RESET} ${DIM}• Nothing will be restored, installed, extracted, or changed.${RESET}\n\n"
  step "Initializing restore engine"
  spinner "Loading restore modules"
  spinner "Checking backup package"
  progress "Verifying SHA256 integrity"
  spinner "Preparing package restoration"
  progress "Restoring installed packages"
  spinner "Rebuilding Termux HOME"
  spinner "Restoring .termux configuration"
  progress "Applying permissions"
  spinner "Refreshing Termux environment"
  progress "Final restore verification"
  printf "\n  ${GREEN}${BOLD}RESTORE DEMO COMPLETE${RESET}\n"
  printf "  ${DIM}This was only a visual mock. No files were touched.${RESET}\n\n"
  return 0
}

[[ "$DEMO" == 1 ]] && demo && exit 0

banner
hide_cursor
printf "  ${DIM}Source:${RESET} ${BACKUP_DIR}\n\n"

[[ -d "$BACKUP_DIR" ]] || fail "Backup directory not found: $BACKUP_DIR"
[[ -f "$BACKUP_DIR/SHA256SUMS.txt" ]] || fail "SHA256SUMS.txt is missing."
[[ -f "$BACKUP_DIR/termux-home.tar.gz" ]] || fail "termux-home.tar.gz is missing. This is not a complete backup."

printf "  ${YELLOW}⚠${RESET} This restore is intended for a fresh/new Termux installation.\n"
printf "  Type ${BOLD}RESTORE${RESET} to continue: "
show_cursor
read -r CONFIRM
hide_cursor
[[ "$CONFIRM" == "RESTORE" ]] || fail "Restore cancelled."

step "Verifying backup integrity"
run "Checking SHA256" bash -c 'cd "$1" && sha256sum -c SHA256SUMS.txt' _ "$BACKUP_DIR" || fail "SHA256 verification failed."

step "Updating package repositories"
pkg update -y || fail "pkg update failed."

step "Restoring package set"
SKIPPED_PKGS=$(mktemp)
if [[ -s "$BACKUP_DIR/packages-clean.txt" ]]; then
  # Packages missing from the current repository would make one big install fail, so filter them out first.
  avail=$(mktemp)
  while IFS= read -r name; do
    [[ -n $name ]] || continue
    if apt-cache show "$name" >/dev/null 2>&1; then echo "$name" >> "$avail"; else echo "$name" >> "$SKIPPED_PKGS"; fi
  done < "$BACKUP_DIR/packages-clean.txt"
  if [[ -s $avail ]] && ! xargs -r pkg install -y < "$avail"; then
    printf "\n  ${YELLOW}⚠${RESET} Bulk install failed. Retrying one package at a time.\n"
    while IFS= read -r name; do
      pkg install -y "$name" </dev/null >/dev/null 2>&1 || echo "$name" >> "$SKIPPED_PKGS"
    done < "$avail"
  fi
  rm -f "$avail"
fi

step "Restoring HOME files"
tmp=$(mktemp)
run "Reading archive" bash -c 'tar -tzvf "$1" | awk "{s+=\$3} END {printf \"%.0f\", s}" > "$2"' _ "$BACKUP_DIR/termux-home.tar.gz" "$tmp"
total=$(cat "$tmp"); rm -f "$tmp"
tar_log=$(mktemp); tar_rc=$(mktemp)
# Unreadable-time warnings on read-only files are harmless and are counted instead of printed.
( set -o pipefail; { LC_ALL=C.UTF-8 tar --checkpoint=51 --checkpoint-action=echo='#' -xzf "$BACKUP_DIR/termux-home.tar.gz" -C "$HOME" 2>&1; echo $? > "$tar_rc"; } | tee "$tar_log" | grep --line-buffered -v ': Cannot utime: ' | meter "$total" )
rc=$(cat "$tar_rc" 2>/dev/null); rc=${rc:-2}
time_warnings=$(grep -c ': Cannot utime: ' "$tar_log")
if ((rc > 1)); then
  real_errors=$(grep '^tar:' "$tar_log" | grep -vE ': Cannot utime: |: #$|Exiting with failure status')
  [[ -z $real_errors ]] || fail "HOME restore failed."
fi
rm -f "$tar_log" "$tar_rc"

step "Restoring .termux configuration"
if tar -tzf "$BACKUP_DIR/termux-config.tar.gz" >/dev/null 2>&1; then
  tar -xzf "$BACKUP_DIR/termux-config.tar.gz" -C "$HOME" || true
fi

step "Fixing SSH permissions"
chmod 700 "$HOME/.ssh" 2>/dev/null || true
chmod 600 "$HOME"/.ssh/* 2>/dev/null || true

printf "\n${GREEN}${BOLD}  ✓ RESTORE COMPLETE${RESET}\n"
printf "  ${DIM}Restart Termux for the cleanest result.${RESET}\n"
((${time_warnings:-0} > 0)) && printf "  ${DIM}File dates could not be set on %s read-only files (contents are fine).${RESET}\n" "$time_warnings"
if [[ -s $SKIPPED_PKGS ]]; then
  printf "  ${YELLOW}⚠${RESET} %s packages were not installed (not in the repository or failed):\n" "$(wc -l < "$SKIPPED_PKGS")"
  sed 's/^/      /' "$SKIPPED_PKGS"
fi
rm -f "$SKIPPED_PKGS"
printf "  ${DIM}Note: programs installed outside pkg (pip, npm, custom builds) are not reinstalled.${RESET}\n"
printf "  ${DIM}termux-prefix.tar.gz was not extracted; it is kept in the backup folder.${RESET}\n\n"
