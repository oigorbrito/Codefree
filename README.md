# Isolated execution branch — CODEFREE

This branch intentionally has a minimal tree, independent of inherited workflow files. Its parent retains history; do not merge into main. Only the standard public-repository GitHub runner is requested; no paid inference, personal model credentials, or cloud provisioning. The test fixture is synthetic and contains no evaluator solutions.

The workflow fetches the exact commit's lab files, validates published archive SHA-256 values, records extracted hashes and the container image digest, and runs in a disposable unprivileged container with network none, read-only root, no secrets or Docker socket. The original Nomos plugin and real Nomos CLI are used; a transparent wrapper records hook traffic and injects an explicit malformed-response fault in a separate arm. No change to upstream. Candidate G2 evidence requires actual tool round-trip plus final response; G3/G4 remain gaps until full contract review including deny, orientation delivery, cancellation and filesystem sentinel tests. Mock is not a benchmark.

Protocol: https://github.com/oigorbrito/Codefree/blob/eee0c5e2429b167b5d50fa8f77ae2e0c9d694a66/research/opencode-nomos/PROTOCOL-AND-EVIDENCE.md

Local Linux alternative: download this branch, run bash lab/run.sh with Docker and public network access; no paid inference. The Python image tag is resolved to and executed by digest; capture that digest for reproduction. The pinned OpenCode v2.4.3 documentation uses providers/package/settings syntax, not the older Arena baseline syntax.

No successful run is assumed until logs are reviewed.
