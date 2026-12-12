# Interactive Bash with a local visualization hook.
source "$HOME/.bashrc"
__explorer_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
if [[ -d "$__explorer_root/cviceni" && "$PWD" != "$__explorer_root/cviceni" && "$PWD" != "$__explorer_root/cviceni/"* ]]; then
    cd "$__explorer_root/cviceni"
fi
HISTFILE="$__explorer_root/.trainer-history"
HISTSIZE=5000
HISTCONTROL=
HISTIGNORE=
shopt -s cmdhist
set -o history
__explorer_last="$(HISTTIMEFORMAT= history 1)"
__explorer_prev="$PWD"
__explorer_sync() {
    local rc=$? line cmd tmp="$__explorer_root/.trainer-cwd.$$"
    line="$(HISTTIMEFORMAT= history 1)"
    if [[ "$line" != "$__explorer_last" && "$line" =~ ^[[:space:]]*[0-9]+[[:space:]]+(.*)$ ]]; then
        cmd="${BASH_REMATCH[1]}"
        # Record only recognized practice commands and only while in the exercise.
        if [[ "$__explorer_prev" == "$__explorer_root/cviceni" || "$__explorer_prev" == "$__explorer_root/cviceni/"* ]]; then
            python3 "$__explorer_root/tools/record.py" "$rc" "$__explorer_prev" "$PWD" "$cmd" 2>/dev/null || true
        fi
        __explorer_last="$line"
    fi
    if printf '%s\n' "$PWD" > "$tmp"; then
        mv -f -- "$tmp" "$__explorer_root/.trainer-cwd"
    fi
    __explorer_prev="$PWD"
    return "$rc"
}
if [[ "$(declare -p PROMPT_COMMAND 2>/dev/null)" == "declare -a"* ]]; then
    PROMPT_COMMAND=(__explorer_sync "${PROMPT_COMMAND[@]}")
else
    PROMPT_COMMAND="__explorer_sync${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
fi
__explorer_sync
