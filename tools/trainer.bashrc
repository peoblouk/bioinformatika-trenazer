# Normal interactive Bash with a read-only Explorer location indicator.
source "$HOME/.bashrc"
__explorer_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
if [[ -d "$__explorer_root/cviceni" && "$PWD" != "$__explorer_root/cviceni" && "$PWD" != "$__explorer_root/cviceni/"* ]]; then
    cd "$__explorer_root/cviceni"
fi
HISTFILE="$__explorer_root/.trainer-history"
HISTSIZE=5000
__explorer_sync() {
    local rc=$? tmp="$__explorer_root/.trainer-cwd.$$"
    if printf '%s\n' "$PWD" > "$tmp"; then
        mv -f -- "$tmp" "$__explorer_root/.trainer-cwd"
    fi
    return "$rc"
}
if [[ "$(declare -p PROMPT_COMMAND 2>/dev/null)" == "declare -a"* ]]; then
    PROMPT_COMMAND=(__explorer_sync "${PROMPT_COMMAND[@]}")
else
    PROMPT_COMMAND="__explorer_sync${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
fi
__explorer_sync
