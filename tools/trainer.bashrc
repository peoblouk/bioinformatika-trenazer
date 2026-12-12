# Dedicated interactive Bash for this practice repository.
source "$HOME/.bashrc"
set +o history
__trainer_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
if [[ -d "$__trainer_root/cviceni" && "$PWD" != "$__trainer_root/cviceni" && "$PWD" != "$__trainer_root/cviceni/"* ]]; then cd "$__trainer_root/cviceni"; fi
HISTFILE="$__trainer_root/.trainer-history"
HISTCONTROL=
HISTIGNORE=
HISTSIZE=5000
shopt -s cmdhist lithist
history -c
history -r 2>/dev/null || true
__trainer_last="$(HISTTIMEFORMAT= history 1)"
__trainer_prev="$PWD"
__trainer_prompt() {
  local result=$? line cmd old="$__trainer_prev"
  line="$(HISTTIMEFORMAT= history 1)"
  if [[ "$line" != "$__trainer_last" && "$line" =~ ^[[:space:]]*[0-9]+[[:space:]]+(.*)$ ]]; then
    cmd="${BASH_REMATCH[1]}"
    if [[ "$old" == "$__trainer_root/cviceni" || "$old" == "$__trainer_root/cviceni/"* ]]; then
      python3 "$__trainer_root/tools/record.py" "$result" "$old" "$PWD" "$cmd" 2>/dev/null || true
    fi
    __trainer_last="$line"
  fi
  __trainer_prev="$PWD"
  return "$result"
}
# Preserve existing prompt hooks, with the recorder first to capture the true status.
if [[ "$(declare -p PROMPT_COMMAND 2>/dev/null)" == "declare -a"* ]]; then
  PROMPT_COMMAND=(__trainer_prompt "${PROMPT_COMMAND[@]}")
else
  PROMPT_COMMAND="__trainer_prompt${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
fi
printf '\nBioinformatika: zadej příkaz podle výukového panelu.\n\n'

set -o history
