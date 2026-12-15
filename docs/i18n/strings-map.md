# Alert Redux 1.5.0: what has to become translatable

Read from `arkane-systems/ha-alert-redux` master at `7d04936` (the merge of PR #60, release 1.4.0, Wed Dec 2 2026). Read-only: nothing was posted on GitHub. Line numbers are from that commit.

*Copied into `docs/i18n/` on 2026-12-15 with the two detail files. Line numbers are from `7d04936`; the `format.ts` ones were corrected on copying. The plan built from these is `plan.md`, beside them.*

## Where things stand

- **The brief is right.** 1.4.0 merged on Dec 2. Your comment on issue #46 (Dec 1) moved the Italian request to the 1.5.0 milestone, because both cards and Alert Redux's own text are still English.
- **Already translated in 1.4.0 (no work for 1.5.0):** everything in `strings.json` → `translations/en.json` and `it.json`. That's 2555 keys each (451 of them distinct English text; the rest are `[%key:…]` references). It covers the config, options and subentry forms, the 10 actions' errors, the 5 Repairs issues, entity names and states, and the selector options.
- **Coverage check:** every `translation_key` used in Python exists in `strings.json` with matching placeholders. Nothing is missing. All 10 `ServiceValidationError`s use `translation_domain` + `translation_key`, and all 5 Repairs issues use a `translation_key`.
- **What's left:** about **70 backend strings** (plus 2 `strftime` formats, voluptuous's and js-yaml's English) and about **240 card strings**. The cards are above FUTURE.md's 150 to 200 estimate, almost entirely because of `describe.ts` (~90 sentence fragments). Without it the cards come to ~149.

Legend: **No** = hard-coded English. **Yes** = goes through HA's translation system now. **Partly** = translated around an English part.

---

## 1. Notification and message text (backend, written by Alert Redux itself)

Mechanism for all of section 1: per-language phrase tables in the package (e.g. `phrases/<lang>.json`), chosen by `hass.config.language` with English as the fallback, plus per-language plural and duration rules. FUTURE.md's open questions apply here: whether a stored setting can pin a language (phones may differ from the server), whether the throttling markers stay fixed for automations, and keeping the notifier free of Alert Redux text (spec §9.1).

| File:line | String or key | Now | Note for 1.5.0 |
|---|---|---|---|
| const.py:279 | `{{ name }} is firing.` (default on message) | No | Also the card's message when no custom one is set, and the fallback when a custom one fails to render. |
| const.py:280 | `{{ name }} is still firing ({{ duration }}).` (reminder) | No | |
| const.py:281 | `{{ name }} stopped firing after {{ duration }}.` (done) | No | |
| const.py:282–284 | `… lost its data; stopped firing after {{ duration }}.` (done, no data) | No | |
| const.py:288–291 | `… stopped firing {{ duration }} ago and hasn't been acknowledged{% if fire_count > 1 %} (fired {{ fire_count }} times){% endif %}.` (latched reminder) | No | The plural is a Jinja branch. Each language needs its own template, or a `fire_count` phrase passed in. |
| const.py:292 | ` It's kept until acknowledged.` (latched suffix) | No | Appended to any done message (notifications.py:71). Better as whole latched variants per language. |
| const.py:293–295 | `… was disabled; stopped firing after {{ duration }}.` (done, disabled) | No | |
| const.py:298, 299 | `[Throttling starts]`, `[Throttling ends]` | No | Prefixed to the message (entity.py:1069, notifications.py:240). Decide whether they stay fixed for automations. |
| const.py:301, 302 | `Quiet hours summary` (title), `While quiet hours were on:` | No | |
| messages.py:124–141 | `readable_duration`: `N day(s)/hour(s)/minute(s)/second(s)`, two parts, joined by a space | No | This is the `duration` template variable everywhere, and it feeds buttons, summaries and voice. `_plural()` only adds "s", so it needs per-language plural rules (Italian `ora/ore`, `minuto/minuti`). |
| notifications.py:85–86 | `Fired {held_fires}× while throttled, most recently {ago}` | No | |
| notifications.py:89, 91 | `still firing`, `stopped firing {ago}` | No | |
| notifications.py:93, 95, 97 | ` after {duration}`, ` (lost its data)`, ` (disabled)` | No | Appended fragments. |
| notifications.py:99–100 | parts joined with `; `, first letter capitalised, `[Throttling ends] {text}.` | No | Sentence-building. Needs whole-sentence templates per language. |
| notifications.py:107, 108 | `just now`, `{duration} ago` | No | Word order differs ("fa", "vor"). |
| notifications.py:360–361 | `{name}: started {clock}, stopped {clock}, fired for {duration}.` | No | Quiet-hours summary line. |
| notifications.py:364–365 | `{name}: first started {clock}, last stopped {clock}, fired {times} times for {duration} in all.` | No | Plural split by `times == 1` only. |
| notifications.py:372 | `at an unknown time` | No | |
| notifications.py:375–376 | `strftime("%a %H:%M")`, `"%H:%M"` | No | English weekday names and a forced 24-hour clock. Needs locale-aware date formatting (e.g. Babel, or a table of weekday names). |
| buttons.py:70 | `Acknowledge` | No | Mobile notification button. |
| buttons.py:73 | `Snooze Alert {readable_duration}` | No | Includes a duration, so it needs the duration rules too. |
| (template variables) | `priority`, `reason`, `end_reason` | No | Codes (`warning`, `done`, `dismissed`) that users may print in their own messages. Consider adding translated companions, e.g. `priority_name`. |

**Count: about 26** (11 in const.py, 12 in notifications.py, 2 in buttons.py, and the `readable_duration` function in messages.py; some rows above group several).

---

## 2. Integration backend (other user-visible text)

| File:line | String or key | Now | Note for 1.5.0 |
|---|---|---|---|
| logbook.py:70–93 | `Superseded by {names}`, `Snoozed until {when}`, `Snooze ran out`, `Lost data from {inputs}`, `Data restored`, `Created`, `Deleted`, `Disabled`, `Suspended until {when}` | No | Phrase tables. The describer runs on the server, so it follows `hass.config.language`, not the viewer's. |
| logbook.py:104, 112, 122 | `unknown`, `unknown inputs`, `another alert` | No | |
| logbook.py:107–108 | `strftime("%H:%M")`, `"%a %d %b %H:%M"` | No | English day and month names, fixed order. |
| logbook.py:112, 122 | lists joined with `, ` | No | Minor; per-language list joining. |
| frontend.py:111–116 | Browser-refresh notification: title `Alert Redux card updated` and body `The Alert Redux card is now version {version}. Refresh your browser …` | No | Phrase tables. |
| portable.py:571–573 | Import problem line `{kind} '{name}': {code} ({detail})` | Partly | Goes into the translated `import_refused` error as `{problems}`. Codes are shown raw (`exists`, `name_exists`, `kind_changed`…). The flow error texts in strings.json could be reused for the shared codes. |
| portable.py:222–305, 699, 729, 744, 800 | ~15 detail messages: `expected a number`, `expected a finite number`, `must not be negative`, `a duration's units are {units}`, `expected a duration`, `expected text`, `expected a list`, `expected a list of triggers`, `reminder intervals must be positive`, `a throttle is [count, minutes]`, `a throttle needs …`, `use overwrite to replace it`, `a name is required`, `the id must be text`, `kind must be one of {kinds}` | No | Phrase tables. |
| portable.py:643, 848 | `str(err)` of voluptuous errors (`extra keys not allowed @ data[...]`) | No | Third-party English. Practical route: a translated generic line plus the raw detail. |
| config_flow.py:1392 | `Deleting this alert leaves their references to it broken.` | Partly | **Not in FUTURE.md.** English inside the translated `{referrers}` placeholder, so it shows in the Italian forms too. |
| config_flow.py:1783 | `Deleting it leaves their references broken.` | Partly | Same, for generators. **Not in FUTURE.md.** |
| config_flow.py:1402 | `{names}. {warning}` / `none.` | Partly | Built in Python because translations can't be conditional. Phrase tables with `hass.config.language`, as the item-dialog dropdowns already do. |
| config_flow.py:1792, 1795 | `none`, `, and {n} more` (generator `{targets}`) | Partly | **Not in FUTURE.md.** Count and "and" need per-language rules. |
| button.py:46 | Proxy button entity name `Snooze {alert_name}` | No | **Not in FUTURE.md.** Can move to HA entity-name translations now: `translation_key` + `translation_placeholders={"name": …}`. No 1.5.0 infrastructure needed. |
| sensor.py:233 | Generator sensor name `Alert Redux generator {name}` | No | **Not in FUTURE.md.** Same fix as above. Both cards strip this English prefix by string match (alerts.ts:99, admin card :620), so translate it only together with a `generator_name` attribute the cards read instead. |
| issues.py:108 | `a deleted generator` (`{missing}` placeholder) | Partly | **Not in FUTURE.md.** English inside a translated Repairs issue. Could become its own issue variant or translation key. |
| notifier/__init__.py:120 | Built-in group name `Fallback` | No | **Not in FUTURE.md.** Shows in alerts' `notifier_groups` attribute. It's the notifier, so the name would be passed in by Alert Redux (spec §9.1). |
| generators.py:340–343 | `{entity_id}: the name template failed ({err}); using the default name` | No | **Not in FUTURE.md.** The generator sensor's `problems` attribute. Includes HA's own TemplateError text. |
| generators.py:330 | Generated alert name `{entity name} {generator name}` | No | No words, but fixed word order. Probably leave it. |
| const.py:39 | Label description `Every Alert Redux alert. New alerts get it automatically.` | No | **Not in FUTURE.md.** Created once in the label registry, so a translation only helps new installs. |
| config_flow.py:387, 465 | Units `s`, `min` on number fields | No | HA usually leaves units as they are. Low priority. |

**Count: about 42** (12 logbook, 2 browser notification, ~17 import problems, 5 config-flow placeholders, and 1 each in button.py, sensor.py, issues.py, the notifier, generators.py and const.py).

---

## 3. Main card (`alert-redux-card.ts`, plus `alerts.ts` and `format.ts`)

The main card uses no HA localization today (no `hass.localize`, `formatEntityState` or `ha-relative-time`). Its dates use `toLocaleString(hass.locale.language)`.

Mechanism for the cards: string tables in the bundle, chosen by `hass.locale.language` with English as the fallback, `Intl.PluralRules` for counts, `Intl.ListFormat` for lists, and HA's own translations wherever they already exist (see the quick wins below). Add a test like `test_translation_matches_en` for the bundle's tables.

| File:line | String | Now | Note |
|---|---|---|---|
| card:92–96 | Editor labels: `Snooze durations`, `Only these areas`, `Only these labels`, `Start with acknowledged alerts hidden`, `Start with only these priorities shown` | No | Card tables (HA doesn't load integration translations for card editors). |
| card:99–102 | Editor helpers (4), e.g. `The snooze menu, in minutes. Leave empty for 15, 30, 60, 120, 240.` | No | The default list is joined with `, `. |
| card:109 | `min` (number suffix) | No | |
| card:251 | `No firing alerts match the filters.`, `No alerts are firing.` | No | |
| card:255–256, 262–263 | `{n} alert(s) hidden by the filters`, `{n} alert(s) disabled` | No | Plural by ternary. Needs `Intl.PluralRules`. |
| card:289, 296 | `Filters` (aria-label), `Hide acknowledged` | No | |
| card:323–324 | `Alert Redux has been updated to {version}. Reload to use the new card.`, `Reload` | No | |
| card:343–344 | `{n} superseded alert(s)` | No | Plural. |
| card:375 | `firing for {elapsed} (since {clock})` | No | English word order. |
| card:381–382 | `stopped {elapsed} ago (at {clock})` | No | English word order; could use `Intl.RelativeTimeFormat`. |
| card:386 | `fired {n}×` | No | Plural, raw number. |
| card:391–392 | `Stopped firing without being acknowledged; kept until it is`, `Unacknowledged` | No | |
| card:399–401, 592–593 | `Missing: {inputs}`, `Waiting for data`, `No data` | No | "No data" exists translated as a state in strings.json. |
| card:421 | `Ends at {clock}` | No | |
| card:443, 452–457 | `Dismiss`, `Snooze`, `Snoozed until {clock}`, `Snoozed · {remaining}` | No | |
| card:467, 470, 477 | `Remove the acknowledgement`, `Acknowledged`, `Acknowledge` | No | "Acknowledged" exists translated as a state. |
| card:494–498 | `Run "{label}"?`, `Confirm`, `Cancel` | No | English quotation marks; `label` is the user's own. |
| card:526–527 | `Snooze for`, `Snooze again for` | No | |
| card:542–553 | `Stay acknowledged until the alert stops firing`, `Keep acknowledged`, `Remove the snooze and the acknowledgement`, `Unsnooze` | No | |
| card:581, 594 | `No data ({n})`, ` · for {elapsed}` | No | |
| card:643 | Card picker description `Shows firing Alert Redux alerts, and lets you acknowledge them.` | No | The name `Alert Redux` can stay. |
| alerts.ts:14–20 | Priority names `Emergency` … `Informational` | No | **Quick win:** already translated in strings.json (`selector.priority`, the `priority` state attribute). Use `formatEntityAttributeValue(entity, "priority")`. |
| format.ts:4–8 | `less than a minute`, `{n} min`, `{h} h {m} min`, `{h} h`, `{d} d {h} h`, `{d} d` | No | Drives every duration on both cards. `Intl.NumberFormat` with `style: "unit"`, or `Intl.DurationFormat` where available. |
| format.ts:21–29 | `clockTime` | Partly | Follows the language, but ignores HA's 12/24-hour, date-format and time-zone settings. HA's own `formatDateTime` helpers or `hass.locale` fields would cover them. |

**Count: about 58** (47 in the card file, 5 priority names, 6 duration patterns).

---

## 4. Admin card (`alert-redux-admin-card.ts`, plus `flow-dialog.ts`, `transfer-dialog.ts`, `describe.ts`, `alerts.ts`, `format.ts`)

Already translated: the add and edit forms (`flow-dialog.ts` loads `config_subentries` and `selector` translations and uses `hass.localize` for titles, descriptions, menus, labels, helpers, errors and abort reasons), and the rows' state and kind (`formatEntityState`, `formatEntityAttributeValue`).

| File:line | String | Now | Note |
|---|---|---|---|
| admin:250–257 | Editor fields `title`, `page_size` | Missing | **A gap today, not only a translation item:** no `computeLabel` or `computeHelper`, so `page_size` probably shows its raw name. |
| admin:343–353 | `Export`, `Import`, `Add alert`, `Add generator` | No | |
| admin:386 | `No alerts are configured.` | No | |
| admin:394, 410 | `{priority} ({n})`, `Generators with no alerts ({n})` | No | Priority from `PRIORITY_NAMES` (see quick wins). |
| admin:425 | `Generator · no matching entities` | No | |
| admin:429–446, 501–539 | `Settings summary of {name}`, `Settings summary`, `Edit {name}`, `Edit`, `Delete {name}`, `Delete` | No | aria-labels and tooltips. |
| admin:464–473 | `Previous page`, `Page {n} of {pages}`, `Next page` | No | |
| admin:494–496, 727, 741–754, 768–770 | Row meta built from fragments: `{kind}, generated · {state} {detail}`, `Generated by {name}`, `until {clock}`, `snoozed until {clock}`, `stopped {clock}`, `since {clock}`, `for {elapsed}`, `Superseded by {names}`, `superseded by {first} +{n}` | No | Sentence-building in English order. Needs whole templates per language. |
| admin:522–583 | `Enable`, `Disable`, `Suspend`, `Suspend for`, `1 week`, `Until…`, `Suspend until` | No | |
| admin:594–611 | Delete dialog: `Delete generator?`, `Delete alert?`, `This deletes <b>{name}</b> and all the alerts it makes.`, `This deletes <b>{name}</b>.`, `Its history stays in the logbook.`, `Alerts that refer to it will keep working but get a Repairs issue: {names}.`, `Cancel`, `Delete` | No | Markup inside sentences: templates need a placeholder for the bold name. |
| admin:843–844 | Card picker name `Alert Redux admin`, description `Lists every Alert Redux alert, …` | No | |
| flow-dialog.ts:169–239 | Fallbacks and buttons: `Edit`, `Add an alert`, `Add a generator`, `Close`, `Cancel`, `Submit`, `This page can't show Home Assistant's forms. …`, `Open Alert Redux settings`, `Loading…`, `Working…` | No | 10 strings. Buttons could use HA's own `ui.common.*` keys through `hass.localize`. |
| transfer-dialog.ts:19–243 | `Settings summary`, `Export definitions`, `Import definitions`, `Close`, `Check`, `Import`, `Copy`, `Download`, `Summary`, `Definition (YAML)`, `Loading…`, two hints, `Definitions to import`, `Replace alerts and generators that already exist` | No | |
| transfer-dialog.ts:282 | `Copied`, `Press Ctrl+C to copy` | No | Also wrong on macOS (Cmd+C). |
| transfer-dialog.ts:308 | `This isn't valid YAML or JSON: {js-yaml message}` | No | js-yaml's ~50 English parser messages come through. Translate the lead-in and leave the detail raw. |
| transfer-dialog.ts:330–334 | `Checked. Nothing has been changed.`, `Imported.`, `Would create`/`Created`, `Would replace`/`Replaced`, `Already the same` | No | |
| describe.ts (whole file) | ~90 fragments: priority and kind words, duration units, and sentences such as `Fires on: …`, `Only while this template is true: …`, `Stays firing for …`, `Notifies: …`, `Reminders: …`, `Throttle: at most {count} per {minutes} min`, `{name} (generator of {kind} alert)`, `Priority: {p}, acknowledgeable`, `On title: "…"`, `Voice proxies: …` | No | **Needs a redesign, not string extraction:** whole sentence templates with named placeholders so each language orders its own sentences, `Intl.ListFormat` for its `and`/`or` lists, a plural for the throttle count, and locale decimals (`durationText` uses `toFixed(3)`). Line 118 builds `Turns on on: …` / `Turns off on: …` from the `on`/`off` keys, which reads awkwardly in English and won't survive translation as it is. |
| alerts.ts:196–215 | State names (6), kind names (8) | Partly | Fallbacks only; the main path is translated. |

**Count: about 192** (42 admin card file, 10 flow-dialog, 25 transfer-dialog, ~90 describe, 19 alerts.ts, 6 format.ts). Both cards together, counting shared strings once: **about 240**.

---

## Not planned for translation (for completeness)

- **Voice:** speech.py has ~26 spoken replies (English plurals, an Oxford-comma list joiner, an English duration parser). voice.py has ~9 sentence templates and a `Couldn't {action} {name}.` fallback. FUTURE.md already rules these out.
- **LLM-facing:** the `PROMPT` in llm.py:19–25 and 4 intent descriptions in voice.py (192, 228, 259, 312). English is normal for tool text.

## Quick wins that don't need the 1.5.0 infrastructure

1. **Priority names on both cards:** read them from HA's translations (`formatEntityAttributeValue(entity, "priority")`, or `hass.localize` on `selector.priority.options`). Italian already exists.
2. **"Acknowledged" and "No data" on the main card:** use `formatEntityState` as the admin card does.
3. **Entity names built in Python** (`Snooze {name}`, `Alert Redux generator {name}`): move to entity-name `translation_key` + `translation_placeholders`. Do the generator one only once the cards stop matching the English prefix.
4. **The admin card editor's labels** for `page_size` (and `title`): a gap in English today.

## Worth checking before designing the card errors

Both cards call `hass.callService` with HA's default error notification still on, then show their own toast with `err.message`. That may show two toasts, or replace HA's translated one with the bare backend message. Not verified against HA's frontend source.

> **Checked 2026-12-15** against the frontend in the test venv (`home-assistant-frontend` 20260826.7): with `notifyOnError` on, HA's `callService` already toasts the error, localized **in the user's language** from the exception's `translation_domain` / `translation_key` / `translation_placeholders` (falling back to "Action failed" and the message), then rethrows. The cards' own `hass-notification` then replaces it with `err.message`, rendered by the backend in the **server's** language. So the main and admin cards' toasts make things worse, not better. The transfer dialog passes `notifyOnError: false` and shows `err.message` in its own box, so it has the same server-language problem.

## Detail files

The two full inventories this map was built from are beside it: `backend-detail.md` and `cards-detail.md`, with every string by line.
