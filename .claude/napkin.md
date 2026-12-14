# Napkin Runbook

## Curation Rules

- Re-prioritize on every read.
- Keep recurring, high-value notes only.
- Keep at most 10 items per category.
- Include a date and a “Do instead” action in each entry.

## Shell & Command Reliability

1. **[2026-12-14] The default npm cache is unwritable in the cloud sandbox.**
   Do instead: run npm or npx with `npm_config_cache="$(mktemp -d /tmp/shvac-npm.XXXXXX)"` set for that invocation.
