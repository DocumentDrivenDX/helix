# HELIX development tasks

# Run all tests
test: test-python-policy test-release-version test-publish-plugin test-verification-contract test-comment-standard test-ux-governance test-plan-execution test-modularity test-agent-diagnostics test-formal-methods test-deploy-artifacts test-skills test-profiles test-plugin-package test-plugin-catalog-resolution test-genie-bundle test-install-consistency test-surface-leakage test-microsite-doctrine test-context-digests test-evolve-impact test-validate-instance test-validate-deliverable test-headline-sync test-deck-render test-demos test-innsigle test-eval-checks test-ci-workflow-coverage test-website-generated-gate test-ci-install-ddx

# documentor (tools/documentor), the host tool behind the guide mode: its own suite and the
# packaged catalog's match with workflows/. CI runs it in the documentor job of .github/workflows/test.yml.
test-documentor:
    cd tools/documentor && uv run just test

# Serve the HELIX microsite at the canonical local review URL.
website-serve:
    bash website/scripts/serve-local.sh

# Validate deploy artifact graph consistency
test-deploy-artifacts:
    bash tests/validate-deploy-artifacts.sh

# Run skill package validation
test-skills:
    bash tests/validate-skills.sh

# Validate graph profile files, profile graphs, and marker profile resolution
test-profiles:
    bash tests/validate-profiles.sh

# Validate generated plugin package layout and source/catalog sync
test-plugin-package:
    bash tests/validate-plugin-package.sh

# Validate catalog fall-through path availability (filesystem only)
test-plugin-catalog-resolution:
    bash tests/validate-plugin-catalog-resolution.sh

# Validate generated Databricks Genie bundle layout and source/catalog sync
test-genie-bundle:
    bash tests/validate-genie-bundle.sh

# Validate install surfaces: manifests agree, one install guide, Copilot file is a pointer
test-install-consistency:
    bash tests/validate-install-consistency.sh

# Validate Frame/TD artifacts do not define exact interface surfaces outside Contract
test-surface-leakage:
    bash tests/validate-surface-leakage.sh

# Validate public microsite doctrine and demo source records
test-microsite-doctrine:
    bash tests/validate-microsite-doctrine.sh

# Test the context digest rules
test-context-digests:
    bash tests/validate-context-digests.sh

# Validate evolve impact tracing over canonical and legacy links
test-evolve-impact:
    bash tests/validate-evolve-impact.sh

# Validate artifact instances against catalog validation blocks
test-validate-instance:
    bash tests/validate-instance.sh

# Run all tests and check for stale references
check: test lint

# Lint for common issues
lint:
    @echo "Checking for stale command references..."
    @! grep -rn 'NEXT_ACTION.*IMPLEMENT\b' workflows/ tests/ --include='*.sh' --include='*.md' 2>/dev/null | grep -v 'BUILD|IMPLEMENT' || (echo "FAIL: stale IMPLEMENT references found" && exit 1)
    @echo "Checking git diff..."
    @git diff --check || true
    @echo "Lint OK"

# Lint hand-authored site prose for AI-writing patterns (see docs/website/CLAUDE.md)
lint-prose:
    vale docs/website/content

# Surface cross-file paragraph duplication that token-level Vale rules miss
check-prose-redundancy:
    uv run --locked python scripts/check-prose-redundancy.py

# Verify generated/published site content is current and complete
test-website-generated:
    bash tests/validate-website-generated.sh

# Validate artifact-type schemas (meta.yml required_sections <-> template.md H2s)
validate-artifact-schemas:
    uv run --locked python scripts/helix_validate_artifact_meta.py

# Check internal links + images in a production-shaped build (with the /helix base path)
check-website-links:
    uv run --project tools/documentor documentor schemas --root .
    cd website && hugo --gc --minify --baseURL "https://documentdrivendx.github.io/helix/" >/dev/null
    uv run --locked python scripts/check-website-links.py

# Exercise the real UMF browser and definition links beneath /helix/.
test-schema-browser:
    cd website && npm run test:schemas

# Install HELIX via DDx (refresh the local snapshot)
install:
    ddx install helix --force

# Build the Databricks Genie skill bundle (dist/genie-bundle/helix/)
genie-build:
    bash scripts/build-genie-bundle.sh

# Install the Genie bundle to a Databricks workspace
# Requires DATABRICKS_HOST and DATABRICKS_TOKEN env vars
genie-install:
    uv run --script scripts/install-genie.py

# Verify a Genie workspace install (static checks, no chat API)
# Requires DATABRICKS_HOST and DATABRICKS_TOKEN env vars
genie-verify:
    uv run --script scripts/verify-genie.py

# Run the per-runtime install test scenarios (Docker + screencasts)
install-test:
    bash tests/install/run-all.sh

# Validate demo session records, renders, and the assertions parser
test-demos:
    bash tests/validate-demos.sh
    PYTHONPATH=. uv run --locked python tests/test_check_assertions_parser.py

# Show test count
count:
    @echo "Skill files: $(find skills -name 'SKILL.md' | wc -l)"
    @echo "Test scripts: $(ls tests/*.sh tests/*.py 2>/dev/null | wc -l)"

# Validate deliverable scripts (deck/one-pager/brief) with check-deliverable.py
test-validate-deliverable:
    bash tests/validate-deliverable.sh

# Render the catalog deck example to pptx with documentor's renderer, validate it, and run deck-qa.py (needs node with pptxgenjs from the documentor cache or PPTXGENJS_NODE_PATH, LibreOffice, pdftoppm)
test-deck-render:
    bash tests/validate-deck-render.sh

# Run the headless skill eval with rubric scoring (calls the host per brief; costs money and minutes)
eval:
    uv run --locked python scripts/run-eval.py --judge

# Keep the ported title rules in sync with sloptimizer's headline fixtures
test-headline-sync:
    bash tests/validate-headline-sync.sh

# Seal microsite content sources with Innsigle colophon attestations: curated pages with the
# human key (needs `op` signed in), generated pages with the build key when INNSIGLE_BUILD_KEY is set
innsigle-seal *ARGS:
    bash scripts/innsigle-seal.sh {{ARGS}}

# One-time: create the CI build key (public half into keys.json, id into config.json); --rotate revokes and replaces it
innsigle-build-key *ARGS:
    bash scripts/innsigle-build-key.sh {{ARGS}}

# Human key endorses the build key so verifiers who pin the house key recognize CI seals
innsigle-endorse:
    bash scripts/innsigle-cli.sh endorse --subject-key-id "$(jq -r '.keys.build.key_id // empty' .innsigle/config.json)" --purpose build-signing

# Gate: every microsite page has a valid, verified Innsigle seal and renders it
test-innsigle:
    bash tests/validate-innsigle.sh

# Validate evaluation checks without calling a model
test-eval-checks:
    uv run --locked python tests/test_eval_checks.py

# Validate source boundary policy, artifact evidence and adopting-project negative controls.
test-modularity:
    uv run --locked python tests/test_modularity.py

# Exercise OTel concern propagation and the published bounded log query.
test-agent-diagnostics:
    uv run --locked python tests/test_agent_diagnostics.py

# Exercise formal concern propagation and the packaged finite lease model.
test-formal-methods:
    uv run --locked python tests/test_formal_methods.py

# Plan execution and tracker opt-in contract regressions
test-plan-execution:
    uv run --locked python tests/test_plan_execution.py

# UX coverage integrity and concern composition; runtime UX is verified in consumers.
test-ux-governance:
    uv run --locked python tests/test_ux_governance.py

# Requirement-linked verification, conditional supplements and naming contracts.
test-verification-contract:
    uv run --locked python tests/test_verification_contract.py

check-comments base="main":
    uv run --locked --script skills/helix/scripts/check-comments.py --base {{quote(base)}}

test-comment-standard:
    uv run --locked python tests/test_comment_standard.py

# Copy the plugin package into a DocumentDrivenDX/plugins checkout (commits and pushes nothing)
publish-plugin checkout:
    bash scripts/build-plugin-package.sh
    uv run --locked python scripts/publish-plugin.py {{quote(absolute_path(checkout))}}

# Publishing into the organization marketplace
test-publish-plugin:
    uv run --locked python tests/test_publish_plugin.py

# Python runs through uv, and no step requires running code
test-python-policy:
    uv run --locked python tests/test_python_policy.py

# Release versions and publication ordering regression checks
test-release-version:
    uv run --locked python tests/test_release_version.py

test-ci-workflow-coverage:
    uv run --locked python tests/test_ci_workflow_coverage.py

test-website-generated-gate:
    uv run --project tools/documentor python tests/test_website_generated_gate.py

test-ci-install-ddx:
    uv run --locked python tests/test_ci_install_ddx.py
