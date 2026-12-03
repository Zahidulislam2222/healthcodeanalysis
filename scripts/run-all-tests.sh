#!/usr/bin/env bash
# Runs every committed offline suite and prints one summary line per suite.
# Exit status is non-zero if any suite fails. Live-stack suites are listed, not run.
set -u
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
failed=0
run() {
  local name="$1"; shift
  local log; log="$(mktemp)"
  if "$@" >"$log" 2>&1; then status=PASS; else status=FAIL; failed=1; fi
  summary="$(grep -E '^(Ran [0-9]+ tests?|RESULTS:|ℹ (pass|fail) [0-9]+)' "$log" | tr '\n' ' ')"
  printf '%-34s %s  %s\n' "$name" "$status" "$summary"
  [ "$status" = FAIL ] && tail -n 25 "$log"
  rm -f "$log"
}
run "native contracts/configuration" python -m unittest discover -s tests -p "test_native_*.py"
run "frontend build" python -m unittest discover -s tests -p test_frontend.py
run "static export" python -m unittest discover -s tests -p test_static_export.py
run "admin security headers" python -m unittest discover -s tests -p test_admin_security_headers.py
run "uptime SLI report" python -m unittest discover -s tests -p test_slo_report.py
run "SEO draft generator" python -m unittest discover -s tests -p test_seo_drafts.py
run "phase 1 toolkit" python tests/test_phase1.py
run "phase 2-4 swap" python tests/test_phase2_4.py
run "phase 6 cloning" python tests/test_phase6.py
run "end-to-end swap" python tests/test_e2e_swap.py
run "frontend calculations + site guide" node --test "frontend/tests/*.test.mjs"
# The AI guide endpoint needs PHP with mbstring (as in the WordPress image). Use the local PHP when it
# has it, otherwise the pinned WordPress image from wordpress-native/.env.example.
php_guide() {
  if command -v php >/dev/null 2>&1 && php -r 'exit(extension_loaded("mbstring") ? 0 : 1);'; then
    php wordpress-native/tests/guide_ai_test.php
  else
    image="$(sed -n 's/^WP_IMAGE=//p' wordpress-native/.env.example)"
    MSYS_NO_PATHCONV=1 docker run --rm -v "$PWD:/src:ro" -w /src --entrypoint php "$image" wordpress-native/tests/guide_ai_test.php
  fi
}
run "AI guide endpoint (PHP)" php_guide
echo "Not run here (need a live local stack): tests/test_job_requirements.py, tests/test_live_integration.py"
exit "$failed"
