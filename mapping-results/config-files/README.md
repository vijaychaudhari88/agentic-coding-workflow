# Config Files — Complete Catalog

**Category:** Configuration Files  
**Total Count:** ~400+ configuration files across all repositories  
**Description:** JSON, YAML, TOML, and other configuration files found across all analyzed repositories.

---

## ⚙️ Config Files by Type

| Type | Count | Primary Repos | Description |
|------|-------|---------------|-------------|
| plugin.json | ~20 | elephant-goldfish-model, agent-skills, skills, superpowers, pstack, claude-code, gstack, dify, ponytail | Plugin manifest files for various AI platforms |
| marketplace.json | ~8 | elephant-goldfish-model, agent-skills, superpowers, pstack | Marketplace listings for skill/plugins |
| pyproject.toml | ~10 | gpt-pilot, langchain, MetaGPT, agno, babyagi, etc. | Python project configuration |
| package.json | ~15 | superpowers, pstack, elephant-goldfish-model, etc. | Node.js project configuration |
| .toml files | ~20 | agent-skills (commands), skills, etc. | TOML configuration files |
| .yaml/.yml files | ~30 | superpowers (.gemini), elephant-goldfish-model (.gemini), etc. | YAML configuration |
| .json files | ~100+ | All repos | JSON configuration files |
| .mdc files | ~5 | pstack, elephent-goldfish-model | Cursor rules files |
| Dockerfile | ~5 | gpt-pilot, claude-code, gstack, etc. | Docker container configuration |
| docker-compose.yml | ~5 | gstack, etc. | Docker compose configuration |
| .github/workflows/*.yml | ~50+ | All repos | GitHub Actions CI/CD workflows |
| .terraform files | ~10 | claude-code, gpt-researcher, agentops | Terraform infrastructure config |
| .sql files | ~50+ | agentops, gstack, dify | SQL migration and schema files |

---

## ⚙️ Config Files by Repository

### elephant-goldfish-model

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| .claude-plugin/plugin.json | Claude plugin config | Configure Claude plugin | Loaded by Claude | Integrate with Claude | JSON config | When Claude starts | `.claude-plugin/plugin.json` |
| .claude-plugin/marketplace.json | Claude marketplace config | Configure Claude marketplace | Loaded by Claude | List in marketplace | JSON config | When Claude starts | `.claude-plugin/marketplace.json` |
| .codex-plugin/plugin.json | Codex plugin config | Configure Codex plugin | Loaded by Codex | Integrate with Codex | JSON config | When Codex starts | `.codex-plugin/plugin.json` |
| .cursor-plugin/plugin.json | Cursor plugin config | Configure Cursor plugin | Loaded by Cursor | Integrate with Cursor | JSON config | When Cursor starts | `.cursor-plugin/plugin.json` |
| .cursor-plugin/marketplace.json | Cursor marketplace config | Configure Cursor marketplace | Loaded by Cursor | List in marketplace | JSON config | When Cursor starts | `.cursor-plugin/marketplace.json` |
| .gemini/config.yaml | Gemini config | Configure Gemini CLI | Loaded by Gemini | Integrate with Gemini | YAML config | When Gemini starts | `.gemini/config.yaml` |
| .gemini/styleguide.md | Gemini styleguide | Define Gemini style guide | Loaded by Gemini | Guide Gemini output | Markdown config | When Gemini starts | `.gemini/styleguide.md` |
| .plugin/plugin.json | Generic plugin config | Configure generic plugin | Loaded by plugin system | Generic plugin integration | JSON config | When plugin loads | `.plugin/plugin.json` |
| .vscode/settings.json | VS Code settings | Configure VS Code | Loaded by VS Code | Customize VS Code behavior | JSON config | When VS Code starts | `.vscode/settings.json` |
| .windsurf/rules/egm.md | Windsurf rules | Define EGM rules for Windsurf | Loaded by Windsurf | Guide Windsurf behavior | Markdown config | When Windsurf starts | `.windsurf/rules/egm.md` |
| .github/dependabot.yml | Dependabot config | Configure Dependabot | Loaded by GitHub | Automate dependency updates | YAML config | During Dependabot runs | `.github/dependabot.yml` |
| .github/workflows/*.yml | CI/CD workflows | Define CI/CD pipelines | Loaded by GitHub Actions | Automate testing/deployment | YAML config | On GitHub events | `.github/workflows/` |

### agent-skills (addyosmani)

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| .claude-plugin/plugin.json | Claude plugin config | Configure Claude plugin | Loaded by Claude | Integrate with Claude | JSON config | When Claude starts | `.claude-plugin/plugin.json` |
| .claude-plugin/marketplace.json | Claude marketplace config | Configure Claude marketplace | Loaded by Claude | List in marketplace | JSON config | When Claude starts | `.claude-plugin/marketplace.json` |
| .codex-plugin/plugin.json | Codex plugin config | Configure Codex plugin | Loaded by Codex | Integrate with Codex | JSON config | When Codex starts | `.codex-plugin/plugin.json` |
| .claude/commands/a11y.toml | a11y command config | Configure accessibility command | Loaded by Claude | Run a11y checks | TOML config | When command invoked | `.claude/commands/a11y.toml` |
| .claude/commands/build.toml | Build command config | Configure build command | Loaded by Claude | Run build process | TOML config | When command invoked | `.claude/commands/build.toml` |
| .claude/commands/code-simplify.toml | Code simplify config | Configure code simplification | Loaded by Claude | Simplify code | TOML config | When command invoked | `.claude/commands/code-simplify.toml` |
| .claude/commands/constraints.toml | Constraints config | Configure constraints | Loaded by Claude | Apply constraints | TOML config | When command invoked | `.claude/commands/constraints.toml` |
| .claude/commands/plan.toml | Plan command config | Configure planning command | Loaded by Claude | Plan tasks | TOML config | When command invoked | `.claude/commands/plan.toml` |
| .claude/commands/review.toml | Review command config | Configure review command | Loaded by Claude | Review code | TOML config | When command invoked | `.claude/commands/review.toml` |
| .claude/commands/ship.toml | Ship command config | Configure shipping command | Loaded by Claude | Ship code | TOML config | When command invoked | `.claude/commands/ship.toml` |
| .claude/commands/spec.toml | Spec command config | Configure spec command | Loaded by Claude | Write specs | TOML config | When command invoked | `.claude/commands/spec.toml` |
| .claude/commands/test.toml | Test command config | Configure test command | Loaded by Claude | Run tests | TOML config | When command invoked | `.claude/commands/test.toml` |
| .claude/commands/webperf.toml | Web perf config | Configure web performance | Loaded by Claude | Check web perf | TOML config | When command invoked | `.claude/commands/webperf.toml` |
| .gemini/commands/*.toml | Gemini command configs | Configure Gemini commands | Loaded by Gemini | Run Gemini commands | TOML config | When command invoked | `.gemini/commands/` |
| commands/a11y.toml | a11y command (generic) | Generic accessibility config | Loaded by skill system | Run a11y checks | TOML config | When command invoked | `commands/a11y.toml` |
| commands/build.toml | Build command (generic) | Generic build config | Loaded by skill system | Run build | TOML config | When command invoked | `commands/build.toml` |
| commands/code-simplify.toml | Code simplify (generic) | Generic simplify config | Loaded by skill system | Simplify code | TOML config | When command invoked | `commands/code-simplify.toml` |
| commands/constraints.toml | Constraints (generic) | Generic constraints config | Loaded by skill system | Apply constraints | TOML config | When command invoked | `commands/constraints.toml` |
| commands/planning.toml | Planning (generic) | Generic planning config | Loaded by skill system | Plan tasks | TOML config | When command invoked | `commands/planning.toml` |
| commands/review.toml | Review (generic) | Generic review config | Loaded by skill system | Review code | TOML config | When command invoked | `commands/review.toml` |
| commands/ship.toml | Ship (generic) | Generic ship config | Loaded by skill system | Ship code | TOML config | When command invoked | `commands/ship.toml` |
| commands/spec.toml | Spec (generic) | Generic spec config | Loaded by skill system | Write specs | TOML config | When command invoked | `commands/spec.toml` |
| commands/test.toml | Test (generic) | Generic test config | Loaded by skill system | Run tests | TOML config | When command invoked | `commands/test.toml` |
| commands/webperf.toml | Web perf (generic) | Generic web perf config | Loaded by skill system | Check web perf | TOML config | When command invoked | `commands/webperf.toml` |

### skills (mattpocock)

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| .claude-plugin/plugin.json | Claude plugin config | Configure Claude plugin | Loaded by Claude | Integrate with Claude | JSON config | When Claude starts | `.claude-plugin/plugin.json` |
| .claude-plugin/marketplace.json | Claude marketplace config | Configure Claude marketplace | Loaded by Claude | List in marketplace | JSON config | When Claude starts | `.claude-plugin/marketplace.json` |
| .changeset/config.json | Changeset config | Configure changesets | Loaded by changeset tool | Manage versioning | JSON config | When using changeset | `.changeset/config.json` |

### superpowers (obra)

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| .antigravity-plugin/plugin.json | Antigravity plugin config | Configure Antigravity plugin | Loaded by Antigravity | Integrate with Antigravity | JSON config | When Antigravity starts | `.antigravity-plugin/plugin.json` |
| .claude-plugin/plugin.json | Claude plugin config | Configure Claude plugin | Loaded by Claude | Integrate with Claude | JSON config | When Claude starts | `.claude-plugin/plugin.json` |
| .claude-plugin/marketplace.json | Claude marketplace config | Configure Claude marketplace | Loaded by Claude | List in marketplace | JSON config | When Claude starts | `.claude-plugin/marketplace.json` |
| .codex-plugin/plugin.json | Codex plugin config | Configure Codex plugin | Loaded by Codex | Integrate with Codex | JSON config | When Codex starts | `.codex-plugin/plugin.json` |
| .cursor-plugin/plugin.json | Cursor plugin config | Configure Cursor plugin | Loaded by Cursor | Integrate with Cursor | JSON config | When Cursor starts | `.cursor-plugin/plugin.json` |
| .devin-plugin/plugin.json | Devin plugin config | Configure Devin plugin | Loaded by Devin | Integrate with Devin | JSON config | When Devin starts | `.devin-plugin/plugin.json` |
| .hermes-plugin/plugin.yaml | Hermes plugin config | Configure Hermes plugin | Loaded by Hermes | Integrate with Hermes | YAML config | When Hermes starts | `.hermes-plugin/plugin.yaml` |
| .kimi-plugin/plugin.json | Kimi plugin config | Configure Kimi plugin | Loaded by Kimi | Integrate with Kimi | JSON config | When Kimi starts | `.kimi-plugin/plugin.json` |
| .muse-plugin/plugin.json | Muse plugin config | Configure Muse plugin | Loaded by Muse | Integrate with Muse | JSON config | When Muse starts | `.muse-plugin/plugin.json` |
| gemini-extension.json | Gemini extension config | Configure Gemini extension | Loaded by Gemini | Integrate with Gemini | JSON config | When Gemini starts | `gemini-extension.json` |
| package.json | Node.js project config | Configure Node.js project | Loaded by npm | Manage dependencies | JSON config | When using npm | `package.json` |
| .pre-commit-config.yaml | Pre-commit config | Configure pre-commit hooks | Loaded by pre-commit | Run hooks before commit | YAML config | Before git commit | `.pre-commit-config.yaml` |
| .version-bump.json | Version bump config | Configure version bumping | Loaded by version tool | Automate versioning | JSON config | When bumping version | `.version-bump.json` |

### plugins/pstack

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| .cursor-plugin/plugin.json | Cursor plugin config | Configure Cursor plugin | Loaded by Cursor | Integrate with Cursor | JSON config | When Cursor starts | `pstack/.cursor-plugin/plugin.json` |
| plugin.json | pstack plugin config | Configure pstack plugin | Loaded by pstack | Integrate with pstack | JSON config | When pstack loads | `pstack/plugin.json` |
| pstack/automations/benny/templates/configuration.example.yaml | Benny config template | Template for Benny configuration | Copied and customized | Configure Benny automation | YAML template | When setting up Benny | `pstack/automations/benny/templates/configuration.example.yaml` |

### claude-code

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| .claude-plugin/marketplace.json | Claude marketplace config | Configure Claude marketplace | Loaded by Claude | List in marketplace | JSON config | When Claude starts | `.claude-plugin/marketplace.json` |
| .devcontainer/devcontainer.json | Devcontainer config | Configure dev container | Loaded by VS Code | Setup dev environment | JSON config | When opening devcontainer | `.devcontainer/devcontainer.json` |
| .github/egress-firewall.yaml | Egress firewall config | Configure egress firewall | Loaded by security | Control outbound traffic | YAML config | During security review | `.github/egress-firewall.yaml` |
| .vscode/extensions.json | VS Code extensions | Configure VS Code extensions | Loaded by VS Code | Manage extensions | JSON config | When VS Code starts | `.vscode/extensions.json` |
| examples/gateway/aws/terraform/*.tf | Terraform config | AWS infrastructure as code | Applied with Terraform | Provision AWS infrastructure | HCL config | When deploying | `examples/gateway/aws/terraform/` |
| examples/gateway/gcp/terraform/*.tf | Terraform config | GCP infrastructure as code | Applied with Terraform | Provision GCP infrastructure | HCL config | When deploying | `examples/gateway/gcp/terraform/` |

### gstack

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| .claude-plugin/marketplace.json | Claude marketplace config | Configure Claude marketplace | Loaded by Claude | List in marketplace | JSON config | When Claude starts | `.claude-plugin/marketplace.json` |
| .env.example | Environment example | Template for env vars | Copied to .env | Configure environment | Env template | When setting up | `.env.example` |
| .github/actions/*.yml | GitHub Actions | Define reusable actions | Used in workflows | Modular CI/CD | YAML config | During workflow runs | `.github/actions/` |
| .github/workflows/*.yml | CI/CD workflows | Define CI/CD pipelines | Loaded by GitHub Actions | Automate testing/deployment | YAML config | On GitHub events | `.github/workflows/` |

### langchain

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| pyproject.toml (multiple) | Python project config | Configure Python packages | Loaded by pip | Manage Python deps | TOML config | When installing | `libs/*/pyproject.toml` |
| pyproject.toml (root) | Root Python config | Configure root package | Loaded by pip | Manage root deps | TOML config | When installing | `pyproject.toml` |

### autogen

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| *.csproj (multiple) | .NET project config | Configure .NET projects | Loaded by dotnet | Manage .NET deps | XML config | When building | `dotnet/*/*.csproj` |
| pyproject.toml (multiple) | Python project config | Configure Python packages | Loaded by pip | Manage Python deps | TOML config | When installing | `python/packages/*/pyproject.toml` |

### MetaGPT

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| pyproject.toml | Python project config | Configure Python package | Loaded by pip | Manage Python deps | TOML config | When installing | `pyproject.toml` |
| .coveragerc | Coverage config | Configure code coverage | Loaded by coverage.py | Measure test coverage | INI config | During testing | `.coveragerc` |
| .dockerignore | Docker ignore | Configure Docker ignore | Loaded by Docker | Exclude files from image | Text config | When building Docker | `.dockerignore` |
| .gitignore | Git ignore | Configure Git ignore | Loaded by Git | Exclude files from version control | Text config | When using Git | `.gitignore` |
| .prettierignore | Prettier ignore | Configure Prettier ignore | Loaded by Prettier | Exclude files from formatting | Text config | When formatting | `.prettierignore` |

### OpenHands

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| helm/agent-canvas/templates/*.yaml | Helm templates | Kubernetes deployment templates | Applied with Helm | Deploy to Kubernetes | YAML config | When deploying | `helm/agent-canvas/templates/` |

### SWE-agent

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| pyproject.toml | Python project config | Configure Python package | Loaded by pip | Manage Python deps | TOML config | When installing | `pyproject.toml` |
| mkdocs.yml | MkDocs config | Configure documentation site | Loaded by MkDocs | Build docs site | YAML config | When building docs | `mkdocs.yml` |

### aider

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| pyproject.toml | Python project config | Configure Python package | Loaded by pip | Manage Python deps | TOML config | When installing | `pyproject.toml` |

### Flowise

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| package.json (multiple) | Node.js project config | Configure Node.js packages | Loaded by npm | Manage dependencies | JSON config | When using npm | `packages/*/package.json` |
| .eslintrc.js | ESLint config | Configure ESLint | Loaded by ESLint | Lint JavaScript | JS config | When linting | `.eslintrc.js` |

### langfuse

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| packages/shared/prisma/migrations/*.sql | SQL migrations | Database schema migrations | Applied with Prisma | Evolve database schema | SQL config | During deployment | `packages/shared/prisma/migrations/` |
| packages/shared/prisma/schema.prisma | Prisma schema | Define database schema | Loaded by Prisma | Define data model | Prisma config | When using Prisma | `packages/shared/prisma/schema.prisma` |

### agentops

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| app/clickhouse/migrations/*.sql | ClickHouse migrations | ClickHouse schema migrations | Applied with ClickHouse | Evolve ClickHouse schema | SQL config | During deployment | `app/clickhouse/migrations/` |
| app/supabase/migrations/*.sql | Supabase migrations | Supabase schema migrations | Applied with Supabase | Evolve Supabase schema | SQL config | During deployment | `app/supabase/migrations/` |

### dify

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| packages/contracts/generated/api/*.ts | API contracts | TypeScript API definitions | Loaded by frontend/backend | Type-safe API contracts | TypeScript config | When building | `packages/contracts/generated/api/` |
| docker/volumes/oceanbase/init.d/*.sql | OceanBase SQL | Database initialization | Applied with OceanBase | Initialize database | SQL config | When starting OceanBase | `docker/volumes/oceanbase/init.d/` |

### ruflo

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| ruflo/src/ruvocal/chart/templates/*.yaml | Helm templates | Kubernetes templates | Applied with Helm | Deploy to Kubernetes | YAML config | When deploying | `ruflo/src/ruvocal/chart/templates/` |
| v3/@claude-flow/plugins/src/integrations/ruvector/migrations/*.sql | SQL migrations | Database migrations | Applied with database | Evolve database schema | SQL config | During deployment | `ruflo/v3/@claude-flow/plugins/src/integrations/ruvector/migrations/` |

### gpt-researcher

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| terraform/*.tf | Terraform config | Infrastructure as code | Applied with Terraform | Provision infrastructure | HCL config | When deploying | `terraform/` |

### guidance

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| client/graphpaper-inline/postcss.config.js | PostCSS config | Configure PostCSS | Loaded by PostCSS | Process CSS | JS config | When building | `client/graphpaper-inline/postcss.config.js` |
| client/graphpaper-inline/rollup.config.mjs | Rollup config | Configure Rollup | Loaded by Rollup | Bundle JavaScript | JS config | When building | `client/graphpaper-inline/rollup.config.mjs` |

---

## ⚙️ Config Files Summary Table

| Repo | Config Count | Primary Types | Notable Configs |
|------|-------------|---------------|-----------------|
| elephant-goldfish-model | 15+ | plugin.json, marketplace.json, yaml, toml | Multi-platform plugin configs |
| agent-skills | 20+ | plugin.json, toml (commands), yaml | Per-command TOML configs |
| skills (mattpocock) | 4+ | plugin.json, json | Changeset config |
| superpowers | 10+ | plugin.json (8 platforms), yaml, json | Largest multi-platform support |
| pstack | 5+ | plugin.json, yaml | Cursor plugin, Benny config |
| claude-code | 10+ | json, yaml, tf (terraform) | Devcontainer, firewall, terraform |
| gstack | 20+ | json, yaml, yml (workflows/actions) | Extensive GitHub Actions |
| langchain | 20+ | toml (pyproject) | Multiple Python packages |
| autogen | 30+ | csproj, toml | .NET + Python dual ecosystem |
| MetaGPT | 10+ | toml, ini, dockerignore | Standard Python project |
| OpenHands | 15+ | yaml (helm) | Kubernetes Helm templates |
| SWE-agent | 5+ | toml, yml | Python project + MkDocs |
| aider | 10+ | toml | Python project |
| Flowise | 20+ | json (package.json), js (eslint) | Node.js monorepo |
| langfuse | 30+ | sql (migrations), prisma | Extensive database schema |
| agentops | 40+ | sql (clickhouse, supabase) | Extensive database migrations |
| dify | 50+ | ts (contracts), sql, json | API contracts, database |
| ruflo | 30+ | yaml (helm), sql (migrations) | K8s templates, DB migrations |
| gpt-researcher | 15+ | tf (terraform) | Infrastructure as code |
| guidance | 10+ | js (postcss, rollup) | Frontend build config |
| ponytail | 5+ | json | Plugin config |
| code-review-graph | 10+ | various | Analysis config |
| Claude-Code-Game-Studios | 5+ | various | Game dev config |
| babyagi | 3+ | various | Simple config |
| 500-AI-Agents-Projects | 3+ | various | List config |
| browser-use | 10+ | various | Browser control config |
| MemGPT | 3+ | various | Minimal config |

---

*Next: See [Agents](./agents/README.md), [Sub-Agents](./sub-agents/README.md)*