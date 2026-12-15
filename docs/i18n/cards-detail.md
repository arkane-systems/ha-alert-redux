# Alert Redux cards: user-facing string inventory

Source: `frontend/src/*.ts` in `ha-alert-redux` (read-only survey, 2026-12-03). Line numbers are from the current checkout.
The built bundle `custom_components/alert_redux/frontend/alert-redux-card.js` was checked: every card string in it is also in `src`. The only extra English text in the bundle is **js-yaml's parser and dumper error messages** (about 50 of them, for example "bad indentation of a mapping entry" or "duplicated mapping key"). They reach the user through the import dialog (see transfer-dialog.ts:308).

**Legend.** **HC** = hard-coded English. **L10N** = already localized, with the mechanism named. **BE** = text that comes from the backend (entity attributes, service errors) and is shown as it is. `${…}` = interpolation. Flags: **[PL]** plural handled in English only, **[CAT]** string concatenation or fragments, **[ORD]** sentence built in English word order, **[FMT]** number, date or duration formatting that ignores the locale (or ignores HA's own locale settings).

## Module usage (from imports)

| Module | Main card | Admin card | User strings? |
|---|---|---|---|
| alerts.ts | yes (`PRIORITY_NAMES`, `DEFAULT_SNOOZE_DURATIONS`, …) | yes (`PRIORITY_NAMES`, `STATE_NAMES`, `KIND_NAMES`, …) | yes |
| format.ts | yes (`clockTime`, `elapsed`, `remaining`, `span`) | yes (`clockTime`, `elapsed`, `span`) | yes |
| styles.ts | yes | yes (and dialogs) | no (CSS only, `content: ""`) |
| types.ts, globals.d.ts | types only | types only | no |
| dialog.ts | no | yes (directly, and through flow-dialog and transfer-dialog) | no own text: the heading comes in as a prop and is used for `<h2>` and `aria-label` |
| flow-dialog.ts | no | yes | yes |
| flow-client.ts | no | yes | no (REST/WS plumbing) |
| transfer-dialog.ts | no | yes | yes |
| describe.ts | no | yes (through transfer-dialog) | yes, many |
| main.ts | entry; imports both cards | | no |

---

## Main card (alert-redux-card.ts + its modules)

The main card uses only the shared modules alerts.ts and format.ts (see the Shared modules section). It uses **no** HA localization at all: no `hass.localize`, no `formatEntityState`, no `formatEntityAttributeValue`, no `ha-relative-time`. The only locale-aware part is `toLocaleString(hass.locale.language)` for dates.

### Visual editor (`getConfigForm`, 90–128)
| Line | String | Where | Status |
|---|---|---|---|
| 92 | `Snooze durations` | editor label | HC |
| 93 | `Only these areas` | editor label | HC |
| 94 | `Only these labels` | editor label | HC |
| 95 | `Start with acknowledged alerts hidden` | editor label | HC |
| 96 | `Start with only these priorities shown` | editor label | HC |
| 99 | `The snooze menu, in minutes. Leave empty for ${15, 30, 60, 120, 240}.` | editor helper | HC [CAT]: the list is joined with `", "`, not `Intl.ListFormat` |
| 100 | `The card shows only alerts in these areas. Leave empty for every alert.` | helper | HC |
| 101 | `The card shows only alerts with one of these labels. Leave empty for every alert.` | helper | HC |
| 102 | `The priorities shown when the card loads; the card's own buttons change them. Leave empty for all.` | helper | HC |
| 109 | `min` | number selector suffix | HC |
| 106 | (title field) | label | `computeLabel` returns undefined, so HA's own editor fallback (the generic card "Title" label) probably shows. Likely **L10N** through HA; worth confirming |
| 120 | priority options use `PRIORITY_NAMES` | select option labels | HC (alerts.ts) |

### Card body
| Line | String | Where | Status |
|---|---|---|---|
| 251 | `No firing alerts match the filters.` | empty state | HC |
| 251 | `No alerts are firing.` | empty state | HC |
| 255–256 | `${hidden} alert`/`alerts` + ` hidden by the filters` | footer line | HC [PL] [CAT] |
| 262–263 | `${disabled} alert`/`alerts` + ` disabled` | footer line | HC [PL] [CAT] |
| 289 | `Filters` | aria-label (filter group) | HC |
| 296 | `Hide acknowledged` | toggle chip | HC |
| 306 | `PRIORITY_NAMES[p]` | priority chips | HC (alerts.ts) |
| 323 | `Alert Redux has been updated to ${version}. Reload to use the new card.` | version banner | HC |
| 324 | `Reload` | banner button | HC |
| 343–344 | `${count} superseded alert`/`alerts` | disclosure button | HC [PL] [CAT] |
| 371 | `PRIORITY_NAMES[priority]` | meta line | HC (alerts.ts) |
| 373, 379, 386 | `·` | meta separators | punctuation; fine |
| 374, 380 | `since.toLocaleString(language)` | tooltips | Intl through `hass.locale.language`, but ignores HA's time_format, date_format and time_zone settings [FMT] |
| 375 | `firing for ${elapsed} (since ${clockTime})` | meta | HC [ORD] [FMT] |
| 381–382 | `stopped ${elapsed} ago (at ${clockTime})` | meta | HC [ORD] [FMT] |
| 386 | `fired ${fireCount}×` | meta | HC [PL] (no plural; the number is not run through Intl) [FMT] |
| 391 | `Stopped firing without being acknowledged; kept until it is` | badge tooltip | HC |
| 392 | `Unacknowledged` | badge | HC |
| 399, 592 | `Missing: ${missingInputs.join(", ")}` | badge tooltip; no-data row | HC [CAT]. The list items are entity IDs (BE) |
| 400, 593 | `Waiting for data` | badge tooltip; no-data row | HC |
| 401 | `No data` | badge | HC (same text as STATE_NAMES.no_data, which the backend translates) |
| 421 | `Ends at ${clockTime}` | progress bar tooltip | HC [FMT] |
| 443 | `Dismiss` | button | HC |
| 452 | `Snoozed until ${clockTime}` | snooze button tooltip | HC [FMT] |
| 452, 457 | `Snooze` | button label and tooltip | HC |
| 456 | `Snoozed · ${remaining}` | button label | HC [CAT] [FMT] (duration from format.ts) |
| 467 | `Remove the acknowledgement` | tooltip | HC |
| 470 | `Acknowledged` | button (state toggle) | HC (the backend translates the "ack" state; the card doesn't use that) |
| 477 | `Acknowledge` | primary button | HC |
| 494 | `Run "${label}"?` | inline confirmation | HC [ORD]; English quotation marks; `label` is the custom button's label (BE) |
| 496 | `Confirm` | button | HC |
| 498 | `Cancel` | button | HC |
| 508 | `${label}` | custom button | BE (the alert's `buttons` attribute, as the user configured it) |
| 526 | `Snooze for` | aria-label (menu group) | HC |
| 527 | `Snooze again for` / `Snooze for` | menu label | HC |
| 534 | `span(minutes*60000)` | snooze duration chips | HC [FMT] (format.ts) |
| 542 | `Stay acknowledged until the alert stops firing` | tooltip | HC |
| 545 | `Keep acknowledged` | chip | HC |
| 550 | `Remove the snooze and the acknowledgement` | tooltip | HC |
| 553 | `Unsnooze` | chip | HC |
| 581 | `No data (${alerts.length})` | section title | HC [CAT] (the count is in parentheses; no plural needed in English) |
| 594 | ` · for ${elapsed}` | no-data row meta | HC [CAT] [ORD] [FMT] |
| 618–620 | `err.message` from `callService` | toast (`hass-notification`) | BE (see Surprises) |
| 642 | `Alert Redux` | card picker name | HC (product name; probably left as it is) |
| 643 | `Shows firing Alert Redux alerts, and lets you acknowledge them.` | card picker description | HC |
| 645 | console banner | console only | not user-facing |

Backend text shown as it is: `alert.name` (friendly_name), `cardMessage` (display_message or message, line 407), custom button labels, the entity IDs in `missingInputs`.

---

## Admin card (alert-redux-admin-card.ts + its modules)

### alert-redux-admin-card.ts
**Visual editor (250–257):** the schema has `title` and `page_size` but **no `computeLabel` or `computeHelper`**. `title` probably gets HA's generic (localized) label. `page_size` has no label of the card's own; it probably shows HA's fallback, which may be the raw name `page_size`. This is a missing string rather than a hard-coded one. It needs a label and a helper either way.

| Line | String | Where | Status |
|---|---|---|---|
| 343 | `Export` | toolbar button | HC |
| 347 | `Import` | toolbar button | HC |
| 350 | `Add alert` | toolbar button | HC |
| 353 | `Add generator` | toolbar button | HC |
| 386 | `No alerts are configured.` | empty state | HC |
| 394 | `${PRIORITY_NAMES[p]} (${total})` | section heading | HC [CAT] |
| 410 | `Generators with no alerts (${n})` | section heading | HC [CAT] |
| 425 | `Generator · no matching entities` | generator row meta | HC |
| 429, 501 | `Settings summary of ${name}` | aria-label | HC [ORD] |
| 430, 502 | `Settings summary` | tooltip | HC (same text as transfer-dialog TITLES.summary) |
| 437, 509 | `Edit ${name}` | aria-label | HC [ORD] |
| 438, 510 | `Edit` | tooltip | HC |
| 445, 538 | `Delete ${name}` | aria-label | HC [ORD] |
| 446, 539 | `Delete` | tooltip | HC |
| 464 | `Previous page` | aria-label | HC |
| 470 | `Page ${page+1} of ${pages}` | pager | HC [ORD] (numbers not run through Intl) |
| 473 | `Next page` | aria-label | HC |
| 494–496 | `${kind}${generated} · ${state} ${detail}${superseded}` | row meta | [CAT] [ORD]: a sentence made of fragments |
| 522 | `Enable` | button | HC |
| 525 | `Disable` | button | HC |
| 532, 583 | `Suspend` | menu button; confirm button | HC |
| 556, 557 | `Suspend for` | aria-label; menu label | HC |
| 564 | `1 week` (special case for 10080), otherwise `span()` | duration chips | HC [FMT] |
| 573 | `Until…` | chip | HC |
| 579 | `Suspend until` | aria-label (datetime-local input) | HC. The input itself is drawn by the browser in the browser's locale |
| 594 | `Delete generator?` / `Delete alert?` | dialog heading | HC |
| 599 | `This deletes <b>${name}</b> and all the alerts it makes.` | dialog body | HC [ORD]; markup inside the sentence |
| 600 | `This deletes <b>${name}</b>.` | dialog body | HC [ORD]; markup inside the sentence |
| 601 | `Its history stays in the logbook.` | dialog body | HC |
| 605–606 | `Alerts that refer to it will keep working but get a Repairs issue: ${referrers.join(", ")}.` | dialog body | HC [CAT]; the names are BE |
| 609 | `Cancel` | dialog button | HC |
| 611 | `Delete` | dialog button | HC |
| 620 | regex `/^Alert Redux generator /` | strips the generator sensor's name | matches backend English (sensor.py:233); see Surprises |
| 712 | `err.message` | toast | BE |
| 718–719 | kind: `hass.formatEntityAttributeValue(entity,"kind")` | row meta | **L10N** (entity `state_attributes.kind` in strings.json); falls back to KIND_NAMES (HC) |
| 727 | `, ` + `generated` + tooltip `Generated by ${name}` | row meta | HC [CAT] [ORD] |
| 732–733 | state: `hass.formatEntityState(entity)` | state pill | **L10N** (entity `state` translations); falls back to STATE_NAMES (HC) |
| 741 | `until ${clockTime}` | row detail | HC [ORD] [FMT] |
| 745 | `snoozed until ${clockTime}` | row detail | HC [ORD] [FMT] |
| 748 | `stopped ${clockTime}` | row detail | HC [ORD] [FMT] |
| 751 | `since ${clockTime}` | row detail | HC [ORD] [FMT] |
| 754 | `for ${elapsed}` | row detail | HC [ORD] [FMT] |
| 768–770 | tooltip `Superseded by ${names.join(", ")}`; text `superseded by ${first}` + ` +${n-1}` | row meta | HC [CAT] [PL] (the "+N" count) |
| 843 | `Alert Redux admin` | card picker name | HC |
| 844 | `Lists every Alert Redux alert, shows its settings, exports and imports definitions, and lets admins add, edit, delete, disable, enable, and suspend alerts.` | card picker description | HC |

The priority names in the headings come from alerts.ts `PRIORITY_NAMES` (HC). The backend translates priority too (`state_attributes.priority`, `selector.priority`), but the cards don't use those translations.

### flow-dialog.ts (admin only)
**Already localized (L10N):** the add and edit forms are HA's own config subentry flows. Lines 125–128 call `hass.loadBackendTranslation("config_subentries"|"selector", "alert_redux")`. `_t()` (155) uses `hass.localize("component.alert_redux.config_subentries.<type>.…")` for the step **title** (168), the step **description** (198, rendered with `ha-markdown`), **menu options** (213), field **labels** and section names (`computeLabel`, 243–255), **helpers** (`computeHelper`, 257–267), **errors** (`computeError`, 230), and **abort reasons** (236). `localizeValue` (229) uses `component.alert_redux.selector.*` for select options. All of this comes from strings.json, which already has an Italian translation (`translations/it.json`).
When a key is missing, the fallback is the raw key (`schema.name`, `option`, `error`, `step.reason`).

| Line | String | Where | Status |
|---|---|---|---|
| 169 | `Edit` / `Add an alert` / `Add a generator` | dialog heading, used only when the step has no translated title | HC |
| 175 | `Close` / `Cancel` | dialog button | HC |
| 179 | `Submit` | dialog button | HC |
| 189–190 | `This page can't show Home Assistant's forms. Use the Alert Redux page in Home Assistant's settings instead.` | fallback text | HC |
| 192 | `Open Alert Redux settings` | button | HC |
| 197 | `Loading…` | status | HC |
| 239 | `Working…` | status (progress or external steps) | HC |
| 135, 280 | `messageOf(err)` | error box | BE (the REST error from `callApi`; not translated) |

### transfer-dialog.ts (admin only)
| Line | String | Where | Status |
|---|---|---|---|
| 19 | `Settings summary` | dialog heading; textarea aria-label | HC |
| 20 | `Export definitions` | heading; aria-label | HC |
| 21 | `Import definitions` | heading | HC |
| 160 | `Close` | button | HC |
| 164 | `Check` | button (dry run) | HC |
| 172 | `Import` | primary button | HC |
| 177 | `Copy` (or the `_note` text) | button | HC |
| 181 | `Download` | button | HC |
| 199 | `Summary` / `Definition (YAML)` | view toggle chips | HC |
| 209 | `Loading…` | textarea placeholder value | HC |
| 213–214 | `This is what the import action takes. Notifier groups are written by name and aren't included.` | hint | HC |
| 223–224 | `Paste definitions exported from Alert Redux (YAML or JSON), or choose a file. Everything is checked first: if anything is wrong, nothing is imported.` | hint | HC |
| 227 | `Definitions to import` | aria-label | HC |
| 228 | `format: alert_redux\nversion: 1\nalerts: []\ngenerators: []` | placeholder | YAML keys: don't translate |
| 235 | `<input type=file>` | file picker | the browser draws it in its own locale ("Choose file" and so on) |
| 243 | `Replace alerts and generators that already exist` | checkbox label | HC |
| 282 | `Copied` / `Press Ctrl+C to copy` | transient button text | HC (on macOS the shortcut is Cmd+C) |
| 287–289 | `alert-redux-${entity or YYYY-MM-DD}.yaml` | download filename | not translated; ISO date, which is fine |
| 308 | `This isn't valid YAML or JSON: ${js-yaml message}` | error | HC + **third-party English** (js-yaml) |
| 330 | `Checked. Nothing has been changed.` / `Imported.` | result | HC |
| 332–334 | `Would create`/`Created`, `Would replace`/`Replaced`, `Already the same` + `: ${names}` | result lines | HC [CAT] (the names are BE) |
| 274, 323 | `messageOf(err)` | error box | BE: export and import service errors. `import_refused` has a translation key, but the import problems inside it are English (portable.py, per FUTURE.md) |
| 270–272 | summary text | textarea | made by describe.ts (below) |

The YAML export (`dump`) is data, not text to translate.

### describe.ts (admin only, through transfer-dialog)
This module builds the whole settings summary from English sentence fragments. Almost every line is [CAT] [ORD]. It needs a per-language rewrite (message templates with named placeholders), not just string lookup. All of it is HC.

| Lines | Strings |
|---|---|
| 10–16 | PRIORITY_NOTES: `emergency`, `critical`, `warning`, `notice`, `informational` (lowercase copies of PRIORITY_NAMES); 209 fallback `warning` |
| 18–27 | KIND_TEXT: `manual`, `state`, `on/off`, `threshold`, `template`, `alert state`, `trigger`, `bus event` |
| 30–53 | `durationText`: `0 s`, units `d`, `h`, `min`, `s` joined with spaces; seconds through `toFixed(3)`, so the decimal point is always `.` [FMT] |
| 62–68 | `triggerText`: fallback `trigger`; `${platform} (${key} ${value}, …)`. Raw keys and JSON (data) [CAT] |
| 77, 95 | `the target entity`, `the target alert` (generator placeholders) |
| 81–85 | `Fired and dismissed by actions (fire, dismiss)`; `Dismissable from the card`; `Ends by itself` + ` after ${dur}` [CAT] |
| 89 | `${target} is "${state}"` [ORD] |
| 92 | `This template is true: ${tpl}` |
| 96 | `${watched} is in state ${states.join(" or ")}`: a disjunction list [CAT] (needs `Intl.ListFormat` with type disjunction) |
| 100–110 | `the value of this template: ${tpl}`; `${target} attribute ${attr}`; `above ${max}`; `below ${min}`; `${value} is ${limits.join(" or ")}`; ` (ends ${hysteresis} inside the limit)` [CAT] [ORD] |
| 113–119 | `template ${tpl}`; `triggers ${t}`; joined with ` and `; `Turns ${side} on: …`, where `side` is the literal **code key** `on`/`off`, so the output reads "Turns on on:" / "Turns off on:" [CAT] [ORD] |
| 123 | `Fires on: ${triggers}` (triggers joined with `; `) |
| 126–128 | `Fires on the event ${type}` + ` with data ${json}` [CAT] |
| 134–137 | `Only while this template is true: ${c}`; `Fires after the condition has held for ${dur}`; `Ends after it has been false for ${dur}`; `No-data grace period: ${dur}` |
| 141–142 | `Stays firing for ${dur}`; `Stays firing for the priority's default duration` |
| 152–161 | target labels `labels`, `areas`, `domains`, `device classes` + `: ${list}`; `entity ID matches ${pattern}`; `excluding ${list}` |
| 168–174 | `acknowledging it also acknowledges this alert`; `acknowledging it also snoozes this alert for ${dur}`; ` (generator)`; ` — ${what}` [CAT] |
| 180–184 | `Notifies: the default groups` / `Notifies: ${list}` / `Notifies: no groups` |
| 188–194 | `Reminders: gaps of ${list} min, the last gap repeating` / `Reminders: none` / `Reminders: the default schedule` |
| 198–199 | `Throttle: at most ${count} per ${minutes} min` [PL] (no plural form) / `Throttle: not throttled` |
| 208 | `${name} (${generator ? "generator of " : ""}${kind} alert)` [CAT] [ORD] (for example "generator of state alert") |
| 210–211 | `Priority: ${p}, ${"can't be acknowledged" \| "acknowledgeable"}` |
| 213 | `Kept until acknowledged, even once it stops firing` |
| 215–218 | `Alert names: ${tpl}`; `Targets: ${…}` with `none` as the fallback; `Subject: ${entity}` |
| 220 | `Fires when: ${line}`, with the following lines indented by two spaces |
| 221–230 | labels `On title`, `On message`, `Card message`, `Reminder title`, `Reminder message`, `Done title`, `Done message` + `: "${text}"` (English quotation marks) |
| 236–238 | ` (unlocked phone only)`; `Notification buttons: ${labels}` |
| 241 | `Snooze button: ${dur}` |
| 245 | `Supersedes: ${…}` (joined with `; `) |
| 247–250 | `switch`, `snooze button` joined with ` and `; `Voice proxies: ${…}` [CAT] |

The values interpolated into the summary (templates, entity IDs, messages, button labels, notifier group names) are the user's configuration (BE) and should stay as they are.

---

## Shared modules (used by both cards)

### alerts.ts (main and admin)
| Line | String | Used by | Status |
|---|---|---|---|
| 14–20 | PRIORITY_NAMES: `Emergency`, `Critical`, `Warning`, `Notice`, `Informational` | main (chips, meta, editor options); admin (section headings) | HC. The translations already exist in strings.json (`selector.priority.options`, `entity…state_attributes.priority`) and could be reached through `hass.localize` or `formatEntityAttributeValue(entity,"priority")` |
| 99 | `Alert Redux generator ` (GENERATOR_PREFIX) | admin (generator names) | not shown; **string-matches** the backend's English sensor name |
| 196–203 | STATE_NAMES: `Idle`, `Active`, `Acknowledged`, `Latched`, `No data`, `Disabled` | admin (fallback only) | HC fallback; the primary path is L10N through `formatEntityState` |
| 206–215 | KIND_NAMES: `Manual`, `State`, `On/off`, `Threshold`, `Template`, `Alert state`, `Trigger`, `Bus event` | admin (fallback only) | HC fallback; the primary path is L10N through `formatEntityAttributeValue` |
| 149, 191, 219 | `localeCompare` without a locale | sorting | uses the browser's default locale, not `hass.locale.language` (minor) |

### format.ts (main and admin)
| Line | String | Status |
|---|---|---|
| 4 | `less than a minute` | HC |
| 5 | `${minutes} min` | HC [FMT] |
| 7 | `${h} h ${m} min` / `${h} h` | HC [FMT] [CAT] |
| 8 | `${d} d ${h} h` / `${d} d` | HC [FMT] [CAT] |
| 21–29 | `clockTime`: `toLocaleString(language, {hour, minute} or {month:"short", day, hour, minute})` | Intl with `hass.locale.language`: locale-aware for language, but **ignores** `hass.locale.time_format` (12/24-hour), `date_format`, and the server/local `time_zone` setting [FMT] |

`span` drives every duration the cards show: "firing for", "stopped … ago", the snooze and suspend chips, "Snoozed · …", "for …". It could use `Intl.NumberFormat` with `style:"unit"` or `Intl.DurationFormat` (where available), or `Intl.RelativeTimeFormat` for "… ago". `ha-relative-time` is not used anywhere.

---

## Counts (distinct hard-coded user-facing strings or templates)

The counts treat each distinct string or template as one entry. Repeats count once. Alternatives inside a ternary count separately. Fallback tables count once per entry. Brand names and punctuation are left out.

| File | Hard-coded | Already L10N | Notes |
|---|---|---|---|
| alert-redux-card.ts | **47** (10 editor + 37 card body and picker) | 0 | plus the HA-generic title label, probably |
| alert-redux-admin-card.ts | **42** | 2 paths (kind, state) | the editor has no labels at all |
| flow-dialog.ts | **10** | all of the form text (strings.json) | |
| transfer-dialog.ts | **25** | 0 | plus js-yaml's English errors |
| describe.ts | **~90** fragments (13 enum words, 5 duration units, ~72 sentence pieces) | 0 | needs a redesign, not string extraction |
| dialog.ts, flow-client.ts, styles.ts, types.ts, main.ts | 0 | – | |
| alerts.ts (shared) | **19** (5 priorities, 6 states, 8 kinds) + 1 matched prefix | – | states and kinds are only fallbacks |
| format.ts (shared) | **6** templates (4 units + "less than a minute") | – | `clockTime` is partly locale-aware |

**Per card:**
- **Main card:** 47 + alerts.ts priorities 5 + format.ts 6 = **~58**.
- **Admin card:** 42 + flow-dialog 10 + transfer-dialog 25 + describe ~90 + alerts.ts 19 + format.ts 6 = **~192**.
- **Both cards (distinct):** **~239**. That is above the FUTURE.md estimate of 150–200, mainly because of describe.ts. Without describe.ts the total is ~149.

---

## Flags summary

- **[PL] plurals:** main card 255–256, 262–263, 343–344 (`alert`/`alerts` ternaries); `fired N×` (386); admin `+N` (768); describe `at most N per M min`; format.ts units (no plural forms, which is fine in English with abbreviations, but not in other languages). There is no `Intl.PluralRules` anywhere.
- **Sentence-building with English order:** main card 375, 381–382, 494, 594; admin row meta 494–496 and 741–754, 599–600 (markup inside the sentence), 727, 770, 429/437/445; the whole of describe.ts; the import results in transfer-dialog.
- **List joins:** `", "` (Missing:, referrers, Superseded by, editor helper, import results, describe), `" or "` and `" and "` (describe). None use `Intl.ListFormat`.
- **Formatting that isn't locale-aware:** all durations (format.ts `span`, describe `durationText` with a `.` decimal); counts and page numbers interpolated raw; `localeCompare` with no locale. Dates use `toLocaleString(hass.locale.language)`, which is locale-aware but ignores HA's 12/24-hour, date-format and time-zone preferences. The admin card's datetime-local input follows the browser's locale, not HA's.

## Surprises

1. **The generator-name prefix is matched in English.** alerts.ts:99 and admin card :620 strip `"Alert Redux generator "` from the sensor's friendly_name. The backend builds that name in English (sensor.py:233, `f"Alert Redux generator {name}"`). If the backend ever translates or renames that sensor, the card's display breaks. It would be better to expose the generator's name as an attribute.
2. **Translations exist but the cards don't use them.** The main card shows priorities, "Acknowledged" and "No data" in hard-coded English, although strings.json already translates the priority attribute, every state, and every kind (it.json already exists). Only the admin card uses `formatEntityState` and `formatEntityAttributeValue`, and only for state and kind; its priority headings are still English.
3. **The admin card's editor has no labels.** `page_size` has no `computeLabel` or `computeHelper` (and neither does `title`), so it probably shows the raw field name. That is a gap now, not just a translation item.
4. **Error toasts may be duplicated or untranslated (not verified).** Both cards call `hass.callService(domain, service, data)` with the default `notifyOnError` and then fire their own `hass-notification` with `err.message`. HA's own call path likely already toasts a localized prefix and message, and the card's toast then replaces it with the bare backend message. That message comes from a `ServiceValidationError` with a translation_key, which the backend renders (probably in the server's language rather than the user's). This is worth checking against HA's `callService` before designing the error strings.
5. **describe.ts bug that translation would expose:** `Turns ${side} on:` puts the code keys `on`/`off` into the sentence, so the summary reads "Turns on on:" and "Turns off on:".
6. **Third-party English:** js-yaml's parser errors (about 50 messages) reach the user through "This isn't valid YAML or JSON: …". Translating them isn't practical; it may be best to show a translated generic line plus the raw parser detail.
7. **Small items:** "Press Ctrl+C to copy" is wrong on macOS. `Run "${label}"?` and describe's `"…"` use English quotation marks. PRIORITY_NAMES and describe's PRIORITY_NOTES/KIND_TEXT duplicate each other, and the backend already has the same words, so there are three copies of the same vocabulary.
