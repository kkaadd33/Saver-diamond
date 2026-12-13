# What we changed in DIAMOND

Base: the official DIAMOND code at commit 5bcd159 (https://github.com/eloialonso/diamond). It is on the branch `diamond-original`; the branches `method-current` and `method-first-version` show the same changes as commits on top of it.

Two patch files show every line we added or changed on top of it:

- `current_method_vs_diamond_5bcd159.patch`: the current method (two imagined rollouts, the disagreement signal, the mask in the
  actor-critic loss, the control arms). 5 files: `src/coroutines/env_loop.py`, `src/envs/world_model_env.py`,
  `src/models/actor_critic.py`, `src/trainer.py`, and the new file `src/saver_sampler.py`. The changed files themselves are in
  `code_saver2_changes/`.
- `first_version_vs_diamond_5bcd159.patch`: the first version (score each imagined frame, regenerate the flagged ones). 2 files:
  `src/envs/world_model_env.py` and the new file `src/saver_sampler.py`. The full tree is in `code_saver/`.

In the patches, paths under `code/` are the original files and paths under `code_saver2/` or `code_saver/` are ours.
With every option switched off, the patched code trains bit-for-bit like the original in a short test
(`saver_atari/RESULT_r6_equivalence.md`).
