# Future possibilities

Improvements we've found and decided not to make yet, with what they'd need and
why they're waiting. Unlike the spec's **[Deferred]** points, these aren't design
decisions: mostly they're newer Home Assistant APIs that would tidy something up
once raising the minimum version (`hacs.json`, currently 2026.6) is worth it,
and features planned for a later release. When one is taken up, remove it from
here; if it changes behaviour, it goes through the spec as usual.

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

## Images on alerts: cameras and image entities

*Planned 2026-12-01, from issue #42. Milestone 1.5.0. A whole feature: it goes
through the phase process, with a real-HA run.*

Issue #42 asks for a camera or image entity on the main card, beside the alert's
message: a doorbell alert, or a leak or smoke alert with a camera in the room.
We sized it for 1.4.0 and chose to wait. The card part on its own is small, but
it would leave out the generator and notification parts people would expect
next.

**The core** (the narrow version, which on its own would have been minor work):

- **An alert setting, *Image entity*:** an optional camera or image entity, in
  the *Messages* section beside the display message, shown as an
  `image_entity` attribute. It needs the forms, strings, stored data, the import
  and export schemas (`portable.py`), the admin card's summary (`describe.ts`),
  the skill, the README, the spec, and the wiki.
- **The main card** (`_renderAlert`, below the message): the entity's
  `entity_picture`, which for a camera is HA's snapshot proxy, with its rotating
  token. A camera's still refreshes every few seconds while the alert is shown,
  as HA's picture cards do. Clicking the picture opens the camera's more-info
  dialog, with its live view. A missing or unavailable entity shows no picture.
  It needs a look on the preview page, with mock pictures, before it's built
  for real, and a real-HA run for the proxy and its tokens.
- **An `image_entity` template variable**, like `icon` (1.4.0, issue #41), so a
  member's data can attach the picture itself, e.g.
  `image: /api/camera_proxy/{{ image_entity }}` (`/api/image_proxy/` for an
  image entity).

**What makes it a whole feature:**

- **Generators.** A generated door alert wants *that door's* camera, not one
  camera for every target. That needs either a template (rendered with
  `target`, giving an entity ID) or a rule such as "a camera in the target's
  area", which is a design decision about how targets map to cameras: none,
  one, or several cameras in an area, and what happens as they change.
- **Notification images, automatically.** A per-member setting like *Show the
  alert's icon*. The platforms differ. The companion app takes an `image` URL
  on both Android and iOS, and on iOS an `entity_id` gives a live camera
  preview. Other members need other things: Telegram takes a photo by URL or
  file, and email has an attachment. The image would have to go with retried
  notifications and ones held for quiet hours (the notifier's `Notification`
  and its store), and it must stay a plain value there, since the notifier is
  self-contained (spec §9.1).
- **Live video on the card**, rather than refreshed stills. It would mean using
  HA's own stream elements (`ha-camera-stream`, `hui-image`), which aren't a
  stable API for custom cards. That's probably best left to the more-info
  dialog.

Why it's waiting: the whole feature needs the phase process, and there isn't
time for it before 1.4.0. The core alone would only whet people's appetites,
especially for generators.

## Translating everything: Alert Redux's own text and the cards

*Planned 2026-12-01, from issue #46. Milestone 1.5.0. A whole feature: it goes
through the phase process, with a real-HA run in another language.*

1.4.0 translates what Home Assistant already translates for an integration
(spec §12.5), with Italian as the first language. Two layers are still English,
and each needs its own infrastructure before any language can be added to it.

**Alert Redux's own text**, which `strings.json` can't hold (hassfest allows
only Home Assistant's own categories):

- the default on, reminder, and done messages and their latched, no-data, and
  disabled variants (`const.py`), and `readable_duration` (`messages.py`), which
  is also the `duration` template variable;
- the throttling summary and its `[Throttling starts]` / `[Throttling ends]`
  markers, and the quiet-hours summary (`notifications.py`);
- the notification buttons' labels, *Acknowledge* and *Snooze Alert 1 hour*
  (`buttons.py`);
- the logbook entries (`logbook.py`), the browser-refresh notification
  (`frontend.py`), and the import problems (`portable.py`).

It needs phrase tables per language (for example a JSON file each in the
package), chosen by `hass.config.language` with English as the fallback, and
plural and duration rules per language. Things to decide: whether a stored
setting can pin a language (notifications reach people whose phones may differ
from the server), whether the markers stay fixed so automations can match them,
and what changes in the notifier, which must stay free of Alert Redux's text
(spec §9.1).

**The cards** (roughly 150–200 strings, including the visual editors and
`describe.ts`, which builds sentences): string tables in the bundle, chosen by
`hass.locale.language` with English as the fallback, `Intl.PluralRules` for
plurals, and `describe.ts` reworked so each language can order its own
sentences. It needs a look on the preview page in each language, and a test
like `test_translation_matches_en` for the bundle's tables.

**Not planned: voice.** The Assist sentences, spoken replies, spoken durations,
and name matching are a grammar per language, and need a native speaker to
test. The README already shows how to add custom sentences in any language.

Why it's waiting: it's a whole feature, there isn't time for it before 1.4.0,
and the forms, where most of the words are, are translated already.

*Update 2026-12-15:* planned in detail in `docs/i18n/plan.md`, with the
decisions made (Babel for plurals, durations, dates, and lists; partial
translations allowed; card phrases served by the backend; 1.5.0 pre-releases
per phase). This entry comes out when phase 16 starts.

## Babel's gaps for Chinese and Arabic

*Found 2026-12-15, trying Babel 2.18.0 for the internationalization plan
(`docs/i18n/plan.md`). Needed only when someone asks for one of these
languages.*

The backend's durations and lists come from Babel (plan decision D8). Two of
its outputs are wrong, in languages we don't have yet:

- **Chinese** (`zh`, `zh-Hans`, `zh-Hans-CN`, …) has no long-form duration
  units in Babel's data. `format_unit(5, "duration-minute", length="long",
  locale="zh")` gives "5 duration-minute"; `length="short"` gives "5分钟".
  Babel doesn't fall back between lengths. The workaround is to fall back to
  the short form ourselves when the long one comes back as the unit's code.
- **Arabic** two-item lists repeat the second item:
  `format_list(["X", "Y"], style="unit-narrow", locale="ar")` gives
  "X وY وY". Lists of three ("X وY وZ") are right. The workaround is to join
  two items with the language's two-item pattern ourselves.

Why it's waiting: we add languages on request or when someone sends one, and
nobody has asked for these yet. Babel may fix both first (the user is
reporting them upstream). When a Chinese or Arabic phrase file arrives, check
these again with the Babel version then current, and work around whatever is
still wrong, with a test.

## Opt-in strict inputs for templates

*Noted 2026-12-01, from issue #38. Not scheduled.*

A template is judged by its result alone (spec §4.4), so a template using
`is_state()` or `| float(0)` reads a missing sensor as an ordinary false. An
alert setting, off by default, could make it stricter: when a template's result
is clear, but an entity Home Assistant recorded it reading is unavailable or
unknown, the alert has no data instead.

It can't be exact, which is why it would be opt-in:

- **Short circuits.** `is_state('a', 'on') and is_state('b', 'on')` doesn't read
  `b` while `a` is off. That's harmless (the result can't depend on `b` then),
  but it means the setting only sees what each render reached.
- **Domain-wide filters** (`states.sensor | selectattr(…)`) record only the
  domain, so their entities can't be checked. Checking every entity in the domain
  instead would make the alert lack data whenever any one sensor was offline.
- **Templates that test for missing data on purpose**, such as
  `is_state('lock.front', 'unavailable')` or `has_value()`, would be turned into
  no data by the very state they look for. The setting would have to be off for
  those, and the form would have to say so.
- It would follow the entities read on every render, not only while there's no
  data, as `sources._TrackedTemplateSource` does now.

Where it would apply: the template kind, the extra condition, on/off template
sides, and threshold templates. It needs a form field, stored data and the import
schema, the skill, and tests of each of the cases above.

Why it's waiting: the documented idioms (`| float` without a default,
`has_value()` with an explicit `none`) cover most needs, and nobody has asked
for it yet. Alert2's author is considering a `missing_data_policy` of their own
(issue #38), which may be worth comparing first.
