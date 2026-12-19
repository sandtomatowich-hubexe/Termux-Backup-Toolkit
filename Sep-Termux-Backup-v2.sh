#!/data/data/com.termux/files/usr/bin/bash

# Sep Termux Backup — Animated / Demo-ready
set -u

BACKUP_DIR="$HOME/storage/shared/Termux-Backup"
DEMO=0
[[ "${1:-}" == "--demo" ]] && DEMO=1

# ---------- UI ----------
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
cleanup_exit(){
  show_cursor
  # An unfinished backup is only ever a staging folder; the last good backup is never touched.
  [[ -n ${STAGE_DIR:-} && -d $STAGE_DIR ]] && rm -rf "$STAGE_DIR"
}
trap cleanup_exit EXIT
trap 'exit 130' INT TERM

line(){ printf "${DIM}────────────────────────────────────────────────────────${RESET}\n"; }

banner(){
  clear 2>/dev/null || true
  local cols i c blocks='' free last='none yet' prev='-' arc="$BACKUP_DIR/termux-home.tar.gz"
  cols=$(width)
  size(){ du -sh "$1" 2>/dev/null | cut -f1; }
  free=$(df -h "$HOME" 2>/dev/null | awk 'NR==2{print $4}')
  [[ -f $arc ]] && last=$(date -r "$arc" '+%d %b %H:%M')
  [[ -f $arc ]] && prev=$(size "$BACKUP_DIR")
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
    "╭───────────── backup ─────────────╮"
    "$(row "$B" "Pkgs" "$(dpkg-query -W 2>/dev/null | wc -l)")"
    "$(row "$B" "HOME" "$(cat "$HOME/.cache/sep-size-HOME" 2>/dev/null || echo 'after 1st run')")"
    "$(row "$B" "PREFIX" "$(cat "$HOME/.cache/sep-size-PREFIX" 2>/dev/null || echo 'after 1st run')")"
    "$(row "$G" "Free" "$free")"
    "$(row "$G" "Last" "$last")"
    "$(row "$G" "Old size" "$prev")"
    "$(row "$G" "Save to" "${BACKUP_DIR##*/}")"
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

fail(){
  printf "\n  ${RED}✗${RESET} %s\n" "$1"
  exit 1
}

pack(){ # ARCHIVE DIR
  local total
  local tmp key=HOME
  [[ $2 == "$PREFIX" ]] && key=PREFIX
  tmp=$(mktemp)
  run "Measuring $key" sh -c 'du -sb "$1" 2>/dev/null | cut -f1 > "$2"' _ "$2" "$tmp"
  total=$(cat "$tmp"); rm -f "$tmp"
  mkdir -p "$HOME/.cache" && numfmt --to=iec "${total:-0}" > "$HOME/.cache/sep-size-$key"
  # tar exit 1 only means a file changed while it was read (normal in a live HOME); 2+ is a real error
  ( set -o pipefail; { LC_ALL=C tar --checkpoint=51 --checkpoint-action=echo='#' -czf "$1" -C "$2" . 2>&1; rc=$?; ((rc==1)) && rc=0; exit "$rc"; } | meter "${total:-1}" )
}

demo(){
  banner
  hide_cursor
  printf "  ${YELLOW}DEMO MODE${RESET} ${DIM}• Nothing will be created, changed, backed up, or deleted.${RESET}\n\n"
  step "Initializing backup engine"
  spinner "Loading backup modules"
  progress "Scanning Termux environment"
  spinner "Reading installed packages"
  spinner "Preparing HOME archive"
  spinner "Preparing PREFIX archive"
  spinner "Preparing .termux configuration"
  progress "Compressing backup data"
  spinner "Generating SHA256 checksums"
  spinner "Building backup manifest"
  progress "Final integrity verification"
  printf "\n  ${GREEN}${BOLD}BACKUP DEMO COMPLETE${RESET}\n"
  printf "  ${DIM}This was only a visual mock. No files were touched.${RESET}\n\n"
  return 0
}

[[ "$DEMO" == 1 ]] && demo && exit 0

banner
hide_cursor
printf "  ${DIM}Destination:${RESET} ${BACKUP_DIR}\n\n"

command -v tar >/dev/null 2>&1 || fail "tar is not available."
command -v sha256sum >/dev/null 2>&1 || fail "sha256sum is not available."

[[ -d "$HOME/storage/shared" ]] || fail "Shared storage is not set up. Run: termux-setup-storage  (then run the backup again)"

# Build the new backup in a staging folder. The last good backup stays untouched until the new one is verified.
FINAL_DIR="$BACKUP_DIR"
PREV_DIR="${FINAL_DIR}-previous"
STAGE_DIR="${FINAL_DIR}-incomplete"
rm -rf "$STAGE_DIR" "$PREV_DIR"
mkdir -p "$STAGE_DIR" || fail "Could not create backup directory."
BACKUP_DIR="$STAGE_DIR"

step "Collecting system information"
{
  echo "Date: $(date)"
  echo "Termux: ${PREFIX:-unknown}"
  echo "Home: ${HOME:-unknown}"
  uname -a
  getprop ro.product.model 2>/dev/null || true
  getprop ro.build.version.release 2>/dev/null || true
} > "$BACKUP_DIR/system-info.txt"

step "Exporting installed packages"
pkg list-installed > "$BACKUP_DIR/packages.txt" 2>/dev/null || true
pkg list-installed 2>/dev/null | sed -n 's/^\([^ ]*\)\/.*/\1/p' > "$BACKUP_DIR/packages-clean.txt"
dpkg-query -W -f='${Package}\t${Version}\n' > "$BACKUP_DIR/dpkg-packages.txt"

step "Packing Termux HOME"
pack "$BACKUP_DIR/termux-home.tar.gz" "$HOME" || fail "HOME archive failed."

step "Packing Termux PREFIX"
pack "$BACKUP_DIR/termux-prefix.tar.gz" "$PREFIX" || fail "PREFIX archive failed."

step "Packing Termux configuration"
tar -czf "$BACKUP_DIR/termux-config.tar.gz" -C "$HOME" .termux 2>/dev/null || true

step "Verifying archives"
run "Checking HOME archive" tar -tzf "$BACKUP_DIR/termux-home.tar.gz" || fail "HOME archive verification failed."
run "Checking PREFIX archive" tar -tzf "$BACKUP_DIR/termux-prefix.tar.gz" || fail "PREFIX archive verification failed."

step "Generating SHA256 checksums"
(
  cd "$BACKUP_DIR" || exit 1
  sha256sum \
    termux-home.tar.gz \
    termux-prefix.tar.gz \
    termux-config.tar.gz \
    packages.txt \
    packages-clean.txt \
    dpkg-packages.txt \
    system-info.txt > SHA256SUMS.txt
) || fail "Checksum generation failed."

step "Writing backup manifest"
{
  echo "SEP TERMUX FULL BACKUP"
  echo "Created: $(date)"
  echo
  echo "Backup directory: $FINAL_DIR"
  echo
  echo "Files:"
  ls -lh "$BACKUP_DIR"
  echo
  echo "SHA256:"
  cat "$BACKUP_DIR/SHA256SUMS.txt"
} > "$BACKUP_DIR/BACKUP-MANIFEST.txt"

step "Saving backup"
if [[ -d "$FINAL_DIR" ]]; then
  mv "$FINAL_DIR" "$PREV_DIR" || fail "Could not set aside the previous backup. It was left in place."
fi
if ! mv "$STAGE_DIR" "$FINAL_DIR"; then
  [[ -d "$PREV_DIR" ]] && mv "$PREV_DIR" "$FINAL_DIR"
  fail "Could not save the new backup. The previous backup was kept."
fi
BACKUP_DIR="$FINAL_DIR"

printf "\n${GREEN}${BOLD}  ✓ BACKUP COMPLETE${RESET}\n"
printf "  ${DIM}Location:${RESET} %s\n" "$FINAL_DIR"
[[ -d "$PREV_DIR" ]] && printf "  ${DIM}Previous backup kept in:${RESET} %s\n" "$PREV_DIR"
printf "\n"
