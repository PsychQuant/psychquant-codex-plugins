# gifthub

## Codex hook limitations

Codex does **not** run this plugin's hooks automatically.

- On entering a repository containing `.claude/.gfs/config.json` or `.gfh.json`, run `"$PLUGIN_ROOT/hooks/session-start.sh"`. The exact reference reports the `gfh` version, layout, update status, and count of small Git LFS pointer files; use `gfh-status` or `gfh-import` for the corresponding manual workflow.
- After a successful non-release `swift build` in the GiftHub source repository, review `hooks/auto-install.sh`. Its source behavior performs a release build and copies `gfh` to `$HOME/bin`; because that is an external install, obtain user authorization before reproducing it. Do not infer success from the build command alone, and do not auto-install in unrelated Swift projects.
