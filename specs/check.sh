#!/usr/bin/env bash
# Runs TLC on every specs/**/MC_*.cfg (ADR 0019).
#
# A config whose name ends in _fails must report a violation of the invariant its
# "\* Violates: <Name>" line names (TLC exit 12). Any other config must report none
# (TLC exit 0). One line per config; exit 1 on any mismatch.
#
# The jar is specs/tla2tools.jar, committed (ADR 0019) and checked against
# specs/tla2tools.sha256 before use:
#   TLA_JAR=specs/tla2tools.jar specs/check.sh        (default: ./tla2tools.jar)
# Each directory under specs/ that holds a config holds exactly one .tla module.
set -u

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
jar="${TLA_JAR:-$root/tla2tools.jar}"

if [ ! -f "$jar" ]; then
  echo "specs/check.sh: no jar at $jar; set TLA_JAR" >&2
  exit 2
fi
jar="$(cd "$(dirname "$jar")" && pwd)/$(basename "$jar")"
want="$(cut -d' ' -f1 "$root/specs/tla2tools.sha256")"
have="$(sha256sum "$jar" | cut -d' ' -f1)"
if [ "$want" != "$have" ]; then
  echo "specs/check.sh: checksum mismatch for $jar" >&2
  echo "  recorded in specs/tla2tools.sha256: $want" >&2
  echo "  this file:                          $have" >&2
  exit 2
fi
echo "jar  sha256 $have  ok"

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

bad=0
count=0
while IFS= read -r cfg; do
  count=$((count + 1))
  dir="$(dirname "$cfg")"
  name="$(basename "$cfg" .cfg)"
  rel="${cfg#"$root"/}"
  mapfile -t modules < <(find "$dir" -maxdepth 1 -name '*.tla' | sort)
  if [ "${#modules[@]}" -ne 1 ]; then
    echo "FAIL $rel: expected one .tla module beside it, found ${#modules[@]}"
    bad=1
    continue
  fi
  # TLC runs on copies, so it leaves nothing in the repository.
  run="$work/$count"
  mkdir -p "$run"
  cp "$dir"/*.tla "$dir"/*.cfg "$run"/
  out="$run/tlc.out"
  (cd "$run" && java -XX:+UseParallelGC -cp "$jar" tlc2.TLC -workers 1 -deadlock \
    -config "$name.cfg" "$(basename "${modules[0]}")") >"$out" 2>&1
  code=$?
  states="$(sed -n 's/.* \([0-9][0-9]*\) distinct states found.*/\1/p' "$out" | tail -n 1)"
  states="${states:-?}"

  case "$name" in
    *_fails)
      inv="$(sed -n 's/^\\\* Violates: *\([A-Za-z0-9_]*\) *$/\1/p' "$cfg" | head -n 1)"
      if [ -z "$inv" ]; then
        echo "FAIL $rel: a _fails config needs a '\\* Violates: <Invariant>' line"
        bad=1
      elif [ "$code" -eq 12 ] && grep -q "Invariant $inv is violated" "$out"; then
        echo "ok   $rel: violation of $inv, as expected (exit 12, $states distinct states)"
      else
        echo "FAIL $rel: expected a violation of $inv, got exit $code"
        bad=1
        tail -n 25 "$out"
      fi
      ;;
    *)
      if [ "$code" -eq 0 ] && grep -q "No error has been found" "$out"; then
        echo "ok   $rel: holds (exit 0, $states distinct states)"
      else
        echo "FAIL $rel: expected no violation, got exit $code"
        bad=1
        tail -n 40 "$out"
      fi
      ;;
  esac
done < <(find "$root/specs" -name 'MC_*.cfg' | sort)

if [ "$count" -eq 0 ]; then
  echo "FAIL no specs/**/MC_*.cfg found"
  exit 1
fi
exit "$bad"
