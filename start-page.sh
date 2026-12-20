#!/bin/sh
# The AutoDL.Art app's start command: serve the static info page on port 6006.
#
# Installed by make-image.sh as /root/manlingshi-node/start-page.sh; the app's start command is
#   bash /root/manlingshi-node/start-page.sh
# AutoDL.Art runs that command after it creates (and, per its API docs, after it powers on) the
# instance; whether it succeeds does not affect the instance. So this script starts the server in
# its own session, returns at once, and is safe to run any number of times: a server it started
# that is still alive is left alone.
#
# Serves only <page dir>/www (index.html and licenses/), read-only, with Python's http.server on
# 0.0.0.0:6006 (AutoDL.Art maps 6006 and 6008 to public http addresses; the platform docs say
# services must listen on 0.0.0.0). Nothing else is exposed: ComfyUI and the node agent are not
# running until the desktop deploys a model, and then only on 127.0.0.1.
#
#   --foreground   run the server in this process instead (for a platform that expects the start
#                  command to keep running)
set -u

here=$(cd "$(dirname "$0")" && pwd -P) || exit 1
www="$here/www"
run="$here/run"
pidfile="$run/page.pid"
port="${MLS_PAGE_PORT:-6006}"

py=""
for cand in /root/miniconda3/bin/python3 /opt/conda/bin/python3 python3 /usr/bin/python3; do
  if "$cand" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 7) else 1)' >/dev/null 2>&1; then
    py=$cand
    break
  fi
done
if [ -z "$py" ]; then
  echo "start-page: 找不到 Python 3" >&2
  exit 1
fi
if [ ! -f "$www/index.html" ]; then
  echo "start-page: 缺少 $www/index.html" >&2
  exit 1
fi

if [ "${1:-}" = "--foreground" ]; then
  exec "$py" -I -m http.server "$port" --bind 0.0.0.0 --directory "$www" >/dev/null 2>&1
fi

# Already running? The pid must still be our http.server (pids are reused after a reboot).
if [ -f "$pidfile" ]; then
  IFS= read -r old <"$pidfile" || old=""
  case "$old" in
    '' | *[!0-9]*) ;;
    *)
      if kill -0 "$old" 2>/dev/null && tr '\0' ' ' 2>/dev/null <"/proc/$old/cmdline" | grep -q "http.server $port"; then
        echo "start-page: 已在运行（pid ${old}，端口 ${port}）"
        exit 0
      fi
      ;;
  esac
fi

mkdir -p "$run" || exit 1
# Request logs go nowhere: no visitor addresses on disk, nothing that grows.
if command -v setsid >/dev/null 2>&1; then
  setsid nohup "$py" -I -m http.server "$port" --bind 0.0.0.0 --directory "$www" </dev/null >/dev/null 2>&1 &
else
  nohup "$py" -I -m http.server "$port" --bind 0.0.0.0 --directory "$www" </dev/null >/dev/null 2>&1 &
fi
pid=$!
printf '%s\n' "$pid" >"$pidfile.tmp" && mv -f "$pidfile.tmp" "$pidfile"
echo "start-page: 已启动（pid ${pid}，端口 ${port}）"
exit 0
