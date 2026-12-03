# Benchmark sampler self-match: reproduction and proposed patch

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

Expected: `no_process_match` rows. Observed on Linux: rows for the sampler and
its invoking shell instead.

## Proposed fix

`sampler-self-match.patch` excludes the sampler, its ancestors, and its helper
process tree by PID ancestry. Other processes with matching command lines remain
eligible, including workloads launched by the same parent as the sampler.

The sampler should observe an independently launched workload: a workload started
as a descendant of the sampler is intentionally excluded. This does not change
the CPU metric (the existing `ps %cpu` is a lifetime average, not interval CPU).

This proposal leaves the existing contributor's files untouched, following
`docs/CONTRIBUTING.md`. Maintainers can apply the patch to the canonical script
if accepted; no board/interface changes are requested.

## Runnable regression check

Requires Linux `/proc`, Bash 4+, Python 3, `patch`, and `sleep`; no ROS2 or Python
packages are required. From the repository root:

```bash
python3 contributions/compute-benchmark/TuanDanhng/test_sampler_patch.py
```

The check copies the canonical script into a temporary directory, applies the
patch, checks Bash syntax, verifies an absent target produces only
`no_process_match`, and verifies an independently launched real target is still
sampled. It does not modify the canonical script.

Validation: regression check passed locally on Linux. No robot, Gazebo, or Pi
benchmark is claimed. AI assistance was used to prepare and test this proposal.
