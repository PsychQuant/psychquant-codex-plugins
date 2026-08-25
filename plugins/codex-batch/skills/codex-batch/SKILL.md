---
name: codex-batch
description: "Generate and run batch Codex CLI jobs — split a large reference document into chunks, parallel-execute codex exec (GPT-5.5 xhigh) with structured prompts, monitor progress. Use when: \"batch generate\", \"codex batch\", \"parallel codex\", \"generate solutions/summaries/translations for each chapter\" Use when the user asks for codex-batch or needs this workflow's documented capabilities."
---

# Codex Batch: Parallel Content Generation with Codex CLI

Generate a shell script that runs `codex exec` in parallel across multiple chunks of a large document, then execute and monitor it.

## Prerequisites

- `/opt/homebrew/bin/codex` installed and authenticated
- `~/.codex/config.toml` configured (model, reasoning effort)

## Step 1: Collect Parameters

Ask the user for these parameters (skip any they've already provided in the argument):

### Required
1. **Reference file** — the large document to use as context (e.g., a textbook .tex file)
2. **Chunks** — how to split the work (chapter numbers, file list, section IDs)
3. **Prompt template** — what to generate for each chunk
4. **Output directory** — where to save results

### Optional (with defaults)
5. **Model** — default: `gpt-5.5`
6. **Reasoning effort** — default: `xhigh`
7. **Output filename pattern** — default: `ch${ch}_output.tex`
8. **Parallel execution** — default: `true` (all chunks at once)
9. **Chunk names** — human-readable names for each chunk (for prompts and logging)

## Step 2: Generate Shell Script

Create a `generate.sh` script in the output directory using the template from `references/script-template.sh`.

### Key script features:
- **Skip existing**: won't overwrite unless `FORCE=1`
- **Logging**: timestamps, elapsed time, file sizes to `progress.log`
- **Retry**: `FORCE=1 ./generate.sh <chunk>` to redo a specific chunk
- **Stdin context**: sends the entire reference file via stdin to codex
- **Non-interactive**: uses `codex exec` with `--full-auto --skip-git-repo-check`

### Prompt template guidelines:
- Tell the model it has the FULL document — "Do NOT search the web"
- Specify output format explicitly (LaTeX only, Markdown only, etc.)
- Include structural requirements (sections, subsections, formatting)
- Use heredoc with variable interpolation for `${ch}`, `${chunk_name}`

## Step 3: Execute

Run the script as a Codex-managed background job. When the environment cannot keep a shell job attached safely, dispatch independent chunks to Codex parallel subagents instead and retain the same output directory and prompt contract:

```bash
# Parallel: launch all chunks at once
cd <output_dir> && bash generate.sh
```

If parallel execution is requested, cap concurrency at the user-provided limit (or a conservative default of 4). A shell implementation may use `&` and `wait`; a subagent implementation must enforce the same cap, wait for every chunk, collect each exit status, and report partial failures without discarding successful outputs:
```bash
max_parallel="${MAX_PARALLEL:-4}"
pids=()
batch_chunks=()
failed_chunks=()

wait_for_batch() {
    local i
    for i in "${!pids[@]}"; do
        if ! wait "${pids[$i]}"; then
            failed_chunks+=("${batch_chunks[$i]}")
        fi
    done
    pids=()
    batch_chunks=()
}

for ch in "${CHAPTERS[@]}"; do
    generate_chunk "$ch" &
    pids+=("$!")
    batch_chunks+=("$ch")
    if [ "${#pids[@]}" -ge "$max_parallel" ]; then
        wait_for_batch
    fi
done
wait_for_batch

if [ "${#failed_chunks[@]}" -gt 0 ]; then
    printf 'Failed chunks: %s\n' "${failed_chunks[*]}" | tee -a progress.log >&2
    exit 1
fi
```

`generate_chunk` must continue writing each chunk's normal output and timing record. The orchestration layer must not overwrite successful files when another chunk fails, and it must include the exact failed chunk list in the final report.

## Step 4: Monitor Progress

Set up a background monitoring task:

```bash
while true; do
    completed=$(ls <output_dir>/<pattern> 2>/dev/null | wc -l)
    running=$(pgrep -f "codex exec" | wc -l)
    echo "[$(date '+%H:%M:%S')] Files: $completed/<total>, Processes: $running/<total>"
    [[ $completed -ge <total> || $running -eq 0 ]] && break
    sleep 120
done
```

Report to user when done with file sizes and any failures.

## Step 5: Post-Processing Checklist

After all chunks complete, remind the user to:
1. **Check for empty/failed outputs**: `find <dir> -name "<pattern>" -empty`
2. **Strip standalone preambles** if outputs have `\documentclass` (common with LaTeX)
3. **Create a main assembly file** if outputs need to be combined
4. **Compile/validate** the combined output
5. **Retry failures**: `FORCE=1 ./generate.sh <failed_chunk>`

## Example Configurations

### Textbook Exercise Solutions (Concise)
```
reference: accumulated.tex (19,657 lines)
chunks: 2 3 4 5 6 7 8 9 10 13
prompt: "Write complete solutions for ALL exercises in Chapter ${ch}"
output: ch${ch}_solutions.tex
format: LaTeX only, \subsection*{Exercise N.M}, align*/equation*
```

### Textbook Exercise Solutions (Detailed 4-Section)
```
reference: accumulated.tex
chunks: 2 3 4 5 6 7 8 9 10 13
prompt: "Write DETAILED STUDY GUIDE with Concept Review / Strategy / Solution / Intuition"
output: detailed/ch${ch}_solutions.tex
format: LaTeX, \paragraph{Concept Review}, \paragraph{Strategy}, etc.
```

### Document Translation
```
reference: book.tex
chunks: 1 2 3 4 5 ...
prompt: "Translate Chapter ${ch} to Traditional Chinese, preserving all LaTeX formatting"
output: ch${ch}_translated.tex
```

### Chapter Summaries
```
reference: textbook.tex
chunks: 1 2 3 ... N
prompt: "Write a 2-page summary of Chapter ${ch} covering key concepts, theorems, and examples"
output: ch${ch}_summary.tex
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Network stream disconnection | Delete empty output, `FORCE=1 ./generate.sh <ch>` |
| Output has `\documentclass` preamble | `sed -i '' '/^\\documentclass/,/^\\begin{document}/d; /^\\end{document}/d'` |
| Undefined commands from stripped preamble | Find `\newcommand` in deleted preamble, replace usages |
| codex hangs | Check `~/.codex/config.toml`, try with explicit `-m gpt-5.5` |
| Rate limiting | Reduce parallel count or add delay between launches |
