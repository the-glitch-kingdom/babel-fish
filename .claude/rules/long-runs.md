# babel-fish — Long Runs

> Written once by babel-fish; yours to edit.

Any test, eval, pipeline or procedure that takes over 10 minutes and will run more than once: time
the first run, then pay the wait once, not once per change. The full run still decides; never trade
accuracy for speed.

1. **Iterate on a fast slice, confirm in full.** Develop against a representative sample, with the
   known hard cases, that runs in minutes. Batch the changes into one full run at the end, or a few
   planned checkpoints. If a batch fails, split it to find the cause.
2. **Never pay twice for the same work.** Cache or checkpoint the expensive stages and rerun only what
   changed. Dry-run one item first, so a typo costs seconds. Run it in the background and keep working.
3. **Make it stick.** When a slow run keeps recurring, build the sample flag or cache into the tool
   and add a pointer to it in the runbook. When the full run disagrees with the slice, fix the slice.
