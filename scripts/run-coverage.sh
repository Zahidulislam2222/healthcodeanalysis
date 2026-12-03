#!/usr/bin/env bash
# Measures Python line coverage for the two builds and every offline Python suite.
# Gates (both must pass):
#   1. The V1 automation toolkit keeps its original 55% floor (the scope that floor was set for).
#   2. All measured Python (scripts/ + wordpress-native/scripts/) stays at or above
#      COVERAGE_TOTAL_FLOOR, a ratchet set from the measured value: raise it, never lower it.
set -eu
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
V1_TOOLKIT="scripts/clone_site.py,scripts/config_validator.py,scripts/content_swapper.py,scripts/deploy_customer.py,scripts/elementor_parser.py,scripts/wp_client.py"
V1_FLOOR=55
COVERAGE_TOTAL_FLOOR=54
cov() { python -m coverage run -a "$@"; }  # source list: pyproject.toml [tool.coverage.run]

python -m coverage erase
cov scripts/build_frontend.py
cov wordpress-native/scripts/build_native.py
for pattern in "test_native_*.py" test_frontend.py test_static_export.py test_admin_security_headers.py test_slo_report.py test_seo_drafts.py; do
  cov -m unittest discover -s tests -p "$pattern"
done
for suite in test_phase1 test_phase2_4 test_phase6 test_e2e_swap; do
  cov "tests/$suite.py"
done

echo "== V1 toolkit (floor ${V1_FLOOR}%) =="
python -m coverage report --include="$V1_TOOLKIT" --fail-under="$V1_FLOOR"
echo "== All measured Python (floor ${COVERAGE_TOTAL_FLOOR}%) =="
python -m coverage report --fail-under="$COVERAGE_TOTAL_FLOOR"
