# Benchmark sampler self-match: reproduction and regression check

The existing sampler matches its own command line: the regex supplied through
`--pattern` is itself part of that command line. Invoking shells and sampler
subprocesses can also match, contaminating CPU/RSS/PSS measurements even when no
workload exists.

## Reproduce

From the repository root, with no workload using this marker:

```bash
bash contributions/compute-benchmark/xbattlax/scripts/measure_ros_processes.sh \
  --pattern oomwoo_no_target_7c91e --duration 1 --interval 1
```

Expected: `no_process_match` rows. Before the fix, Linux reported the sampler
and its invoking shell instead.

## Fix and provenance

The fix proposed in [PR #89](https://github.com/makerspet/oomwoo/pull/89) was
applied to the canonical sampler in
[PR #90](https://github.com/makerspet/oomwoo/pull/90). It excludes the sampler,
its ancestors, and its helper process tree by PID ancestry. Other processes
with matching command lines remain eligible, including workloads launched by
the same parent as the sampler.

The sampler should observe an independently launched workload: a workload started
as a descendant of the sampler is intentionally excluded. This does not change
the CPU metric (the existing `ps %cpu` is a lifetime average, not interval CPU).

`sampler-self-match.patch` is retained as a historical record of the proposal;
do not apply it to the already fixed script.

## Runnable regression check

The functional check requires Linux `/proc`, Bash 4+, Python 3, and `sleep`;
it skips on other platforms. No ROS2, `patch`, or Python packages are required.
From the repository root:

```bash
python3 contributions/compute-benchmark/TuanDanhng/test_sampler_patch.py
```

The check tests the canonical script directly: it checks Bash syntax, verifies
an absent target produces only `no_process_match`, and verifies an independently
launched real target is still sampled. It does not modify the canonical script.

No robot, Gazebo, or Pi benchmark is claimed. AI assistance was used to prepare
and test the original proposal and this follow-up.
