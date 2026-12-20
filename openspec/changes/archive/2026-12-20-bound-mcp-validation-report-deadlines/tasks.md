# Tasks

- [x] Reproduce expired success in the actual strict MCP handler during response
  preparation, report serialization and report installation.
- [x] Apply the original request deadline at validation phase boundaries, prepare
  the response before optional report serialization, and reuse the atomic
  no-overwrite write path.
- [x] Verify fictional regressions for deadline refusal, publication cleanup,
  competing output and on-time compatibility. Run the applicable local checks.
- [x] Update the MCP permissions guide, roadmap and active OpenSpec inventory.
- [x] Complete independent local technical review.
- [ ] Deliver through a reviewed PR and verify merged CI before archival.
