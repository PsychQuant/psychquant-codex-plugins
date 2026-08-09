# lean-prover

## Codex hook limitations

Codex does **not** run the source `PostToolUse` build hook automatically. After every write or edit to a `.lean` file outside `.lake/`, locate the nearest parent containing `lakefile.toml` or `lakefile.lean` and run `lake build` there. The exact replacement reference is `hooks/lake-build-on-edit.sh`; report build errors and the remaining `sorry` count before continuing. Use `status` for project status and `lean-prover` or `codex-prove-assist` for proof work, but never mark a proof task complete while this manual build check is failing.
