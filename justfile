test: test-python-policy test-release-version test-publish-plugin test-verification-contract test-comment-standard test-ux-governance test-plan-execution test-modularity test-agent-diagnostics test-formal-methods test-deploy-artifacts test-skills test-profiles test-plugin-package test-plugin-catalog-resolution test-genie-bundle test-install-consistency test-surface-leakage test-microsite-doctrine test-context-digests test-evolve-impact test-validate-instance test-validate-deliverable test-headline-sync test-deck-render test-demos test-innsigle test-eval-checks test-ci-workflow-coverage test-website-generated-gate test-ci-install-ddx test-genie-install-safety test-refresh test-align-check

test-documentor:
    cd tools/documentor && uv run just test

website-serve:
    bash website/scripts/serve-local.sh

test-deploy-artifacts:
    bash tests/validate-deploy-artifacts.sh

test-skills:
    bash tests/validate-skills.sh

test-profiles:
    bash tests/validate-profiles.sh

test-plugin-package:
    bash tests/validate-plugin-package.sh

test-plugin-catalog-resolution:
    bash tests/validate-plugin-catalog-resolution.sh

test-genie-bundle:
    bash tests/validate-genie-bundle.sh

test-install-consistency:
    bash tests/validate-install-consistency.sh

test-surface-leakage:
    bash tests/validate-surface-leakage.sh

test-microsite-doctrine:
    bash tests/validate-microsite-doctrine.sh

test-context-digests:
    bash tests/validate-context-digests.sh

test-evolve-impact:
    bash tests/validate-evolve-impact.sh

test-validate-instance:
    bash tests/validate-instance.sh

check: test lint

lint:
    @echo "Checking for stale command references..."
    @! grep -rn 'NEXT_ACTION.*IMPLEMENT\b' workflows/ tests/ --include='*.sh' --include='*.md' 2>/dev/null | grep -v 'BUILD|IMPLEMENT' || (echo "FAIL: stale IMPLEMENT references found" && exit 1)
    @echo "Checking git diff..."
    @git diff --check || true
    @echo "Lint OK"

lint-prose:
    vale docs/website/content

check-prose-redundancy:
    uv run --locked python scripts/check-prose-redundancy.py

test-website-generated:
    bash tests/validate-website-generated.sh

validate-artifact-schemas:
    uv run --locked python scripts/helix_validate_artifact_meta.py

check-website-links:
    uv run --project tools/documentor documentor schemas --root .
    cd website && hugo --gc --minify --baseURL "https://documentdrivendx.github.io/helix/" >/dev/null
    uv run --locked python scripts/check-website-links.py

test-schema-browser:
    cd website && npm run test:schemas

install:
    ddx install helix --force

genie-build:
    bash scripts/build-genie-bundle.sh

genie-install:
    uv run --script scripts/install-genie.py

genie-verify:
    uv run --script scripts/verify-genie.py

install-test:
    bash tests/install/run-all.sh

test-demos:
    bash tests/validate-demos.sh
    PYTHONPATH=. uv run --locked python tests/test_check_assertions_parser.py

count:
    @echo "Skill files: $(find skills -name 'SKILL.md' | wc -l)"
    @echo "Test scripts: $(ls tests/*.sh tests/*.py 2>/dev/null | wc -l)"

test-validate-deliverable:
    bash tests/validate-deliverable.sh

test-deck-render:
    bash tests/validate-deck-render.sh

eval:
    uv run --locked python scripts/run-eval.py --judge

test-headline-sync:
    bash tests/validate-headline-sync.sh

innsigle-seal *ARGS:
    bash scripts/innsigle-seal.sh {{ARGS}}

innsigle-build-key *ARGS:
    bash scripts/innsigle-build-key.sh {{ARGS}}

innsigle-endorse:
    bash scripts/innsigle-cli.sh endorse --subject-key-id "$(jq -r '.keys.build.key_id // empty' .innsigle/config.json)" --purpose build-signing

test-innsigle:
    bash tests/validate-innsigle.sh

test-eval-checks:
    uv run --locked python tests/test_eval_checks.py

test-modularity:
    uv run --locked python tests/test_modularity.py

test-agent-diagnostics:
    uv run --locked python tests/test_agent_diagnostics.py

test-formal-methods:
    uv run --locked python tests/test_formal_methods.py

test-plan-execution:
    uv run --locked python tests/test_plan_execution.py

test-ux-governance:
    uv run --locked python tests/test_ux_governance.py

test-verification-contract:
    uv run --locked python tests/test_verification_contract.py

check-comments base="main":
    uv run --locked --script skills/helix/scripts/check-comments.py --base {{quote(base)}}

test-comment-standard:
    uv run --locked python tests/test_comment_standard.py

publish-plugin checkout:
    bash scripts/build-plugin-package.sh
    uv run --locked python scripts/publish-plugin.py {{quote(absolute_path(checkout))}}

test-publish-plugin:
    uv run --locked python tests/test_publish_plugin.py

test-python-policy:
    uv run --locked python tests/test_python_policy.py

test-release-version:
    uv run --locked python tests/test_release_version.py

test-ci-workflow-coverage:
    uv run --locked python tests/test_ci_workflow_coverage.py

test-website-generated-gate:
    uv run --project tools/documentor python tests/test_website_generated_gate.py

test-ci-install-ddx:
    uv run --locked python tests/test_ci_install_ddx.py

test-genie-install-safety:
    uv run --locked python tests/test_genie_install_safety.py

test-refresh:
    bash tests/refresh/run.sh

test-align-check:
    uv run --locked python tests/test_align_check.py
