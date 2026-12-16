# Executor evidence — 2026-12-16

## Verified execution in current Linux environment

The official binaries are absent from PATH; DNS for github.com fails (curl exit 6). No download or hash verification of binaries occurred. Docker absent.

A synthetic test (not OpenCode or Nomos) succeeded using outer unshare -Urnm, mount --make-rprivate /, read-only bind mount of a synthetic sentinel, loopback activation, then nested unshare --map-user=65534 --map-group=65534 -U and setpriv --no-new-privs. Observed output:

```json
{"uid":65534,"gid":65534,"cap_eff":"0000000000000000","route":"header only; no routes","loopback_roundtrip":true,"external_connect_errno":101,"protected_write_blocked":true,"protected_errno":30,"workspace_write":true}
```

Direct unshare -nm failed EPERM; mount with mapped non-root directly failed; explicit bounding set changes failed. The nested namespace variant above succeeded. This demonstrates selected OS primitives only; not complete filesystem confidentiality, arbitrary process containment, or actual product behavior. G4 remains GAP.

## Isolated GitHub runner branch

lab/opencode-nomos-executor contains only lab files, not inherited workflows, and no main changes. Parent history is retained. Initial commit 4bb3e233c68e0f38ad673135f7a86936c7eeba31; execution-request commit 8f9cae478ec60e48b0360751944d7d7912785949. Standard public Ubuntu runner, timeout 10 min, permissions {}, no secrets, no paid inference, Docker --network none, read-only root, cap-drop ALL, unprivileged UID. Archives pinned by published digest; extracted hashes recorded if run. Uses pinned official plugin template, v2.4.3 providers/package/settings syntax and local synthetic HTTP provider. Real hook subprocess traffic traced by wrapper; separate malformed response fault arm. G2 candidate only after tool round-trip and final response; G3/G4 deliberately not auto-closed. Remaining tests include orientation/advisory delivery, explicit deny, synthetic idle continuation, cancellation, full sentinel and other transport failures.

GitHub API reported zero push workflow runs for both initial commit and execution-request commit at time of query. No dispatch tool available; cause of no run not established. No inference or infrastructure spend initiated. Runner scripts committed, not verified by execution. See https://github.com/oigorbrito/Codefree/tree/lab/opencode-nomos-executor . Local alternative: on a Linux machine with Docker and public downloads, clone that branch and bash lab/run.sh. Existing main and upstreams untouched.

## Gate state

G0 GAP (artifact bytes not checked); G1 PASS documentary; G2 GAP; G3 GAP; G4 GAP (partial synthetic OS test now succeeds); G5 GAP (budget authorization required); G6/G7 NOT_APPLICABLE; G8 GAP. No causal or economic conclusion. No merge.
