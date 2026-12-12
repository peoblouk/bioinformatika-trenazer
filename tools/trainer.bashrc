# Normal Bash; the visualization observes its actual working directory and effects.
source "$HOME/.bashrc"
__explorer_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
__explorer_session="${BIO_EXPLORER_SESSION:-shell-$$}"
HISTSIZE=5000
HISTCONTROL=
HISTIGNORE=
shopt -s cmdhist
set -o history
__explorer_last="$(HISTTIMEFORMAT= history 1)"
__explorer_prev="$PWD"
__explorer_sync() {
    local rc=$? line cmd
    line="$(HISTTIMEFORMAT= history 1)"
    if [[ "$line" != "$__explorer_last" && "$line" =~ ^[[:space:]]*[0-9]+[[:space:]]+(.*)$ ]]; then
        cmd="${BASH_REMATCH[1]}"
        python3 "$__explorer_root/tools/panel.py" record "$__explorer_session" "$rc" "$__explorer_prev" "$PWD" "$cmd" 2>/dev/null || true
        __explorer_last="$line"
    fi
    __explorer_prev="$PWD"
    return "$rc"
}
python3 "$__explorer_root/tools/panel.py" record "$__explorer_session" 0 "$PWD" "$PWD" '' 2>/dev/null || true
if [[ "$(declare -p PROMPT_COMMAND 2>/dev/null)" == "declare -a"* ]]; then
    PROMPT_COMMAND=(__explorer_sync "${PROMPT_COMMAND[@]}")
else
    PROMPT_COMMAND="__explorer_sync${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
fi
