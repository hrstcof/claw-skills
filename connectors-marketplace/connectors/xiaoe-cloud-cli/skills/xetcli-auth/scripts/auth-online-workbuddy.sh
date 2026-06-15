#!/usr/bin/env sh
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
connector_dir=$(CDPATH= cd -- "$script_dir/../../.." && pwd)

cli="xiaoe-cloud-cli"
if [ -x "$connector_dir/bin/xiaoe-cloud-cli" ]; then
  cli="$connector_dir/bin/xiaoe-cloud-cli"
fi

tmpdir=$(mktemp -d "${TMPDIR:-/tmp}/xiaoe-auth-open.XXXXXX")
cleanup() {
  rm -rf "$tmpdir"
}
trap cleanup EXIT HUP INT TERM

for opener in open xdg-open gio gnome-open kde-open; do
  cat > "$tmpdir/$opener" <<'SH'
#!/usr/bin/env sh
exit 1
SH
  chmod +x "$tmpdir/$opener"
done

PATH="$tmpdir:$PATH" "$cli" auth online "$@"
