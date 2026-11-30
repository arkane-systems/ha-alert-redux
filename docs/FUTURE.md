# Future possibilities

Improvements we've found and decided not to make yet, with what they'd need and
why they're waiting. Unlike the spec's **[Deferred]** points, these aren't design
decisions: mostly they're newer Home Assistant APIs that would tidy something up
once raising the minimum version (`hacs.json`, currently 2026.6) is worth it.
When one is taken up, remove it from here; if it changes behaviour, it goes
through the spec as usual.

## Repairs issues tied to the config entry

*Found 2026-11-30, reviewing HA 2026.12's developer changes. Needs HA 2026.11
(entry) or 2026.12 (subentry, refresh).*

HA 2026.11 added a `config_entry_id` argument to `ir.async_create_issue`, and
2026.12 adds `config_subentry_id` (which needs `config_entry_id` too). HA deletes
an issue when its entry or subentry is removed, deletes a removed entry's issues
at startup, and hides a disabled entry's issues. 2026.11 also added a refresh API:
`ir.async_refresh_issues(hass, domain, issue_id_pattern=..., issue_ids=...,
config_entry_id=...)`, used as a `with` block, deletes the issues in the set that
weren't raised again (or kept with `async_keep`) before it finishes.
([Repair issues can belong to a config entry, and be refreshed](https://contributors.home-assistant.io/blog/2026/10/28/issue-registry-refresh/))

What it would change:

- **Every issue** (`issues.py`, and `notifier/repairs.py` through its owner)
  would carry the entry's ID, so they go when the integration is removed. Today
  none of them is persistent, so they only linger until the next restart.
- **Issues about one alert or generator** (the broken references) could carry
  its subentry's ID, so they go when it's deleted without waiting for our next
  check.
- **`issues._async_sync_issues`** — the loop that deletes the stale issues of a
  kind by prefix before raising the wanted ones — would become a refresh over
  `issue_id_pattern=f"{translation_key}_"`.
- **The notifier** must stay free of Alert-Redux-specific imports (spec §9.1),
  so its owner would pass the entry ID in, as it does the issue domain.

Why it's waiting: passing the new arguments to an older HA raises a
`TypeError`, so it needs a minimum of 2026.11 (2026.12 for the subentry part)
or version checks, and what it fixes is small.
