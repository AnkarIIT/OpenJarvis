# Hermes → Jarvis Rebranding Plan

## Already Completed
- `pyproject.toml`: `name = "jarvis-agent"`, scripts: `jarvis`, `jarvis-agent`, `jarvis-acp`
- `jarvis_constants.py`: Full Jarvis home/state constants with backward-compat aliases
- `cli.py`: Imports from `jarvis_cli`, not `hermes_cli`
- `jarvis_cli/`: Full CLI implementation
- `jarvis_state.py` and family: Full state management

## Still Needs Work

### 1. `jarvis_state_holders.py` - Replace `_HERMES_EXECUTABLES` etc.
- `_HERMES_EXECUTABLES = frozenset({"hermes", "hermes-agent", "hermes-acp"})` → `_JARVIS_EXECUTABLES = frozenset({"jarvis", "jarvis-agent", "jarvis-acp"})`
- `_HERMES_PYTHON_MODULES = frozenset({"acp_adapter", "jarvis_cli.main"})` 
- `_HERMES_PYTHON_SCRIPTS = frozenset({"jarvis_cli/main.py", "run_agent.py"})`
- `_looks_like_hermes()` → `_looks_like_jarvis()`

### 2. `setup.py` - Update "Hermes" references
- Block message mentions "Hermes Agent"
- Nix build comment mentions "Hermes package derivation"

### 3. Logger names: "hermes_state" → "jarvis_state"
- `jarvis_state_common.py`: logger = logging.getLogger("hermes_state")
- `jarvis_state_errors.py`: 
- `jarvis_state_compression.py`:
- `jarvis_state_fts.py`:
- `jarvis_state_holders.py`:
- `jarvis_state_gateway.py`:
- `jarvis_state_dbfile.py`:
- `jarvis_startup_watchdog.py`:
- `jarvis_state_schema.py`:

### 4. `HERMES_HOME` env var → `JARVIS_HOME`
- Consistently use `JARVIS_HOME` throughout
- Keep `HERMES_HOME` as deprecated backward-compat alias in `jarvis_constants.py`
- Update all `os.environ.get("HERMES_HOME", ...)` to `os.environ.get("JARVIS_HOME", ...)` 
- Update docs and comments

### 5. `acp_adapter/` - Update references
- "hermes-agent" → "jarvis-agent"
- "hermes-acp" → "jarvis-acp"
- Auth method IDs: "hermes-setup" → "jarvis-setup"

### 6. `cron/` - Update HERMES_HOME references
- `cron/jobs.py`, `cron/scheduler.py`, `cron/scheduler_script.py`, etc.

### 7. `hermes_cli/` - Make compat layer or remove
- Currently minimal (only `web_dist`)
- Should either be a compat shim or be removed

### 8. `providers/` - Update references
- "hermes-agent" in `providers/__init__.py`

### 9. Documentation
- `AGENTS.md`, `ANALYSIS.md`, `README.md` references

### 10. `acp_adapter/auth.py`
- `TERMINAL_SETUP_AUTH_METHOD_ID = "hermes-setup"` → `"jarvis-setup"`

## Implementation Priority

**Phase 1 (Critical - run-time impact):**
1. `jarvis_state_holders.py` - executable/module/script frozensets
2. Logger name changes across `jarvis_state_*.py`
3. `HERMES_HOME` → `JARVIS_HOME` throughout codebase

**Phase 2 (Build/package impact):**
4. `setup.py` - "Hermes" → "Jarvis"
5. `pyproject.toml` - verify consistency

**Phase 3 (API/Compat impact):**
6. `acp_adapter/` - auth method IDs, toolsets
7. `hermes_cli/` - compat layer

**Phase 4 (Documentation):**
8. Docs and comments update