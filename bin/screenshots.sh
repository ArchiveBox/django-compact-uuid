#!/usr/bin/env bash
# Run under xvfb-run with the installed wheel.
set -euo pipefail
out=$(realpath "$1")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
wagtail start library
cd library
uv run python manage.py migrate --no-input -v 0
cat > "$work/bashrc" <<'RC'
PS1='\[\e[1;36m\]\W \[\e[1;32m\]$\[\e[0m\] '
export PYTHON_BASIC_REPL=1
RC

send() {
    xdotool type --delay 1 -- "$1"
    xdotool key Return
}

wait_for() {
    until grep -aqF "$1" "$work/terminal.log"; do
        if ! kill -0 "$term" 2>/dev/null || grep -aq Traceback "$work/terminal.log"; then
            cat "$work/terminal.log"
            exit 1
        fi
        sleep 0.05
    done
}

xterm -u8 +lc -fa 'DejaVu Sans Mono' -fs 13 -geometry 80x14 -b 20 \
    -fg '#e2e8f0' -bg '#101923' -xrm 'XTerm*color10: #75d8a6' \
    -xrm 'XTerm*color14: #63d7ed' -xrm 'XTerm*color3: #f5cc72' \
    -e script -qefc "bash --rcfile $work/bashrc -i" "$work/terminal.log" &
term=$!
window=$(xdotool search --sync --onlyvisible --pid "$term" | head -1)
xdotool windowfocus "$window"
send 'uv run python manage.py shell -v 0'
wait_for '>>>'
send 'from django_compact_uuid import compact_uuid, uuid7'
send 'token = uuid7()'
send 'str(token)'
send 'token.version'
send 'compact_uuid(str(token))'
wait_for "CompactUUID('"
import -window "$window" "$out/uuid7.png"
xdotool key ctrl+l
# Wagtail installs a real home page with a UUID shared by its translations.
send 'from wagtail.models import Page, Site'
send 'home = Site.objects.get(is_default_site=True).root_page'
send 'home.title'
send 'home.translation_key'
send 'key = compact_uuid(home.translation_key)'
send 'str(key)'
send 'key == home.translation_key'
wait_for 'True'
import -window "$window" "$out/home.png"
xdotool key ctrl+l
send 'suffix = str(key)[-12:]'
send 'suffix'
send 'pages = Page.objects.filter(translation_key__suffix=suffix)'
send 'list(pages.values_list("title", "url_path"))'
wait_for '/home/'
send 'pages.get(pk=home.pk).slug'
wait_for "'home'"
import -window "$window" "$out/suffix.png"
send 'exit()'
send 'exit'
wait "$term"
