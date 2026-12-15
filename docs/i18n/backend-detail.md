# Alert Redux backend: hard-coded user-visible strings (1.4.0 inventory)

Repo: `ha-alert-redux`, package `custom_components/alert_redux/`. Read-only audit of
the Python code, for the 1.5.0 "Translating everything" work (docs/FUTURE.md,
SPEC §12.5). Line numbers are as checked out on 2026-12-03.

"Translatable now" means: **yes** = goes through HA's translation system
(strings.json / translations/*.json); **no** = English hard-coded in Python.

Legend for where the user sees it: **NOTIF** notification text (every notifier
member, including the persistent-notification fallback), **ATTR** entity
attribute (more-info, card, templates), **NAME** entity/label name, **LOG** HA
logbook, **PN** persistent notification, **REP** Repairs, **FORM** config/subentry
form, **ERR** error toast/response from an action, **TPL** template variable that
users put in their own message text.

---

## Translation files: counts and coverage

- `strings.json`: **2555 leaf strings**, of which **451 are own English text** and
  2104 are `[%key:…]` references (most of the subentry forms reuse each other).
  Sections: config 3, config_subentries 2352, options 44, services 44,
  selector 52, entity 40, exceptions 10, issues 10.
- `translations/en.json`: 2555 (identical structure). `translations/it.json`:
  2555 leaves, all resolved text (0 references), same keys.

### translation_key cross-check (Python vs strings.json)

All keys used in Python exist, with matching placeholders. **No missing keys.**

| Kind | Keys used in code | In strings.json |
|---|---|---|
| Exceptions (10) | not_set_up, not_exportable, import_refused, not_generator (`__init__.py`); suspend_in_past, no_such_button, not_acknowledgeable, not_manual (`entity.py`); proxy_without_alert, not_firing (`proxies.py`) | all 10 present; placeholders `{entity_id}`, `{label}`, `{problems}` match |
| Repairs issues (5) | default_groups_unset, broken_reference, broken_generator_reference (`issues.py`); notify_action_missing, quiet_entity_missing (`notifier/repairs.py`) | all 5 present; placeholders `{count}/{alerts}`, `{alert}/{missing}`, `{generator}/{missing}`, `{group}/{action}`, `{entity}/{used_by}` match |
| Entities | alert entity `_attr_translation_key="alert"` (entity.py:298); summary sensors highest_priority, highest_unacked_priority, firing, active, acknowledged, superseded, latched, no_data, disabled (sensor.py:66/81) | all present (states + priority/kind state attributes) |
| Selectors | priority, quiet_threshold, quiet_behaviour, alert_states, buttons, actions, supersedes, generator_supersedes, propagation, mobile | all present; object-selector field names (label/action/require_unlock; action/data/target/mobile/keep_on_ack/clear_when_ended/quiet_data/show_icon; alert/generator/propagation/snooze_duration) match |
| Flow errors | alert flow: 22 codes from validation.py + name_exists/invalid_throttle/invalid_schedule; generator: + targets_required, relationship_target; group: name_exists, action_missing, invalid_data, no_members; options: invalid_schedule, invalid_throttle | all present. (Generator error list lacks event_type_missing / invalid_event_data, but those are unreachable: generators have no event kinds.) |
| Menus / steps | alert menu 8 kinds, generator menu 5 kinds, every `reconfigure_<kind>` step | all present |

### (a) Exceptions raised to users

Every `ServiceValidationError` uses `translation_domain` + `translation_key`
(10 sites, listed above). **No plain-English user-facing exceptions.** Plain
`ValueError`s in `model.py:96, 99, 203` are caught by the config flow and mapped to
error keys (config_flow.py:244, 251, 1185, 1336, 1651), so never shown.
`notifier/members.py:67, 128` (`"{member} doesn't exist or is unavailable"`) and
`notifier/__init__.py:287` (`"timed out while Home Assistant was down"`) only reach
the log. Caveats:
- `import_refused`'s `{problems}` placeholder is English built in Python (see
  portable.py below), so the toast is translated around an English body.
- voice.py:184 speaks `str(err)` of these exceptions; HA renders that in English
  regardless of language (voice is English anyway).

### (b) Repairs issues

All five use `translation_key`. Two placeholders carry English built in Python:
- issues.py:108 `"a deleted generator"` -> `{missing}` of broken_generator_reference. **no**
- List placeholders joined with `", "`: issues.py:54 `{alerts}`, notifier/__init__.py:912
  `{used_by}` (group names). Separator is English-style; minor.

---

## By file: untranslated user-facing strings

### const.py — default messages, markers, label (13)

| Line | String | Seen in | Now |
|---|---|---|---|
| 279 | `{{ name }} is firing.` (DEFAULT_ON_MESSAGE) | NOTIF on; ATTR `message` (card) when no custom message; also fallback when a custom on message fails to render (messages.py:162–164, notifications.py) | no |
| 280 | `{{ name }} is still firing ({{ duration }}).` (reminder) | NOTIF | no |
| 281 | `{{ name }} stopped firing after {{ duration }}.` (done) | NOTIF | no |
| 282–284 | `{{ name }} lost its data; stopped firing after {{ duration }}.` (done, no data) | NOTIF | no |
| 288–291 | `{{ name }} stopped firing {{ duration }} ago and hasn't been acknowledged{% if fire_count > 1 %} (fired {{ fire_count }} times){% endif %}.` (latched reminder) | NOTIF | no — **plural/conditional in Jinja** |
| 292 | `" It's kept until acknowledged."` (LATCHED_DONE_SUFFIX) | NOTIF, **appended** to any done message (notifications.py:71) | no — sentence-building |
| 293–295 | `{{ name }} was disabled; stopped firing after {{ duration }}.` (done, disabled) | NOTIF | no |
| 298 | `[Throttling starts]` | NOTIF, **prefixed** to the on message with a space (entity.py:1069, notifications.py:240–241) | no (FUTURE.md: may stay fixed for automations) |
| 299 | `[Throttling ends]` | NOTIF, prefix of throttle summary | no (same) |
| 301 | `Quiet hours summary` | NOTIF title | no |
| 302 | `While quiet hours were on:` | NOTIF heading line | no |
| 37 | `Alert Redux` (ALERTS_LABEL_NAME) | NAME: HA label created once (labels.py:35–39) | no — product name, fine to keep |
| 39 | `Every Alert Redux alert. New alerts get it automatically.` | label description in Settings > Labels | no — **not in FUTURE.md** |

All 7 messages use `name`, `duration` (English, see messages.py), `fire_count`.
Created once; label name/description are stored in the registry, so a later
translation only affects new installs.

### messages.py — readable_duration (`duration` TPL) (3 units + plural)

| Line | String | Seen in | Now |
|---|---|---|---|
| 124–141 | `readable_duration`: `"{n} second(s)"`, `"{n} day(s)/hour(s)/minute(s)"`, joined with `" "`, at most 2 parts | TPL `duration` in every message (messages.py:113); also used by buttons.py:73, notifications.py:93/108/357, speech.py:209/291 | no |

- **Plural**: `_plural()` (line 140) is English-only: singular when 1, else `+s`.
  Needs per-language plural rules (e.g. Italian `ora/ore`, `minuto/minuti`; Slavic
  3-form plurals).
- **Sentence-building**: parts joined by space, no "and"; number-before-unit order.
- Other template variables are machine codes, not prose, but end up in text if
  users template them: `priority` (`"warning"` etc., untranslated enum value),
  `reason` (`on/reminder/done`), `end_reason` (`resolved/dismissed/no_data/disabled`).
  Worth documenting; a translated `priority_name` variable may be wanted.

### notifications.py — throttle and quiet-hours summaries (12)

| Line | String | Seen in | Now |
|---|---|---|---|
| 85–86 | `Fired {held_fires}× while throttled, most recently {ago}` | NOTIF (throttle summary) | no |
| 89 | `still firing` | NOTIF | no |
| 91 | `stopped firing {ago}` | NOTIF | no |
| 93 | `" after {readable_duration}"` (appended) | NOTIF | no |
| 95 | `" (lost its data)"` (appended) | NOTIF | no |
| 97 | `" (disabled)"` (appended) | NOTIF | no |
| 99–100 | parts joined `"; "`, first letter upper-cased, `"{[Throttling ends]} {text}."` | NOTIF | no — **sentence-building + capitalisation trick** |
| 107 | `just now` | NOTIF (via `_ago`) | no |
| 108 | `{duration} ago` | NOTIF | no — word order varies by language ("fa"/"vor") |
| 360–361 | `{name}: started {clock}, stopped {clock}, fired for {duration}.` | NOTIF (quiet-hours summary line) | no |
| 364–365 | `{name}: first started {clock}, last stopped {clock}, fired {times} times for {duration} in all.` | NOTIF | no — **plural** split by `times == 1` (line 358) only |
| 372 | `at an unknown time` | NOTIF | no |
| 375 / 376 | `strftime("%a %H:%M")` / `"%H:%M"` | NOTIF | no — `%a` gives English weekday (C locale); 24-hour clock forced |
| 334 | `f"{title}: {message}"` lines; 341 `"\n".join([heading, *lines])` | NOTIF | layout only |

Note the "×" glyph (85) and `fire_count` "N times" — two different plural styles.

### buttons.py / button.py — notification buttons and proxy entity name (3)

| Line | String | Seen in | Now |
|---|---|---|---|
| buttons.py:70 | `Acknowledge` | NOTIF button label (mobile app actions) | no |
| buttons.py:73 | `Snooze Alert {readable_duration}` | NOTIF button label | no — includes duration + plural |
| button.py:46 | `Snooze {alert_name}` | NAME of the proxy snooze button entity (spec §14.2) | no — **not in FUTURE.md**. Could be an HA entity name translation with a `{name}` placeholder (translation_key + translation_placeholders), so translatable via strings.json today. |

(`buttons.py:111` `f"{DOMAIN} button {key}"` is a task name, internal.) Custom
button labels are user data.

### logbook.py — event descriptions (11 + formatting)

| Line | String | Seen in | Now |
|---|---|---|---|
| 70 | `Superseded by {names}` | LOG | no |
| 74 | `Snoozed until {when}` | LOG | no |
| 76 | `Snooze ran out` | LOG | no |
| 80 | `Lost data from {inputs}` | LOG | no |
| 82 | `Data restored` | LOG | no |
| 83 | `Created` | LOG | no |
| 84 | `Deleted` | LOG | no |
| 92 | `Disabled` | LOG | no (but same word as the translated state) |
| 93 | `Suspended until {when}` | LOG | no |
| 104 | `unknown` (time fallback) | LOG | no |
| 112 | `unknown inputs` | LOG | no |
| 122 | `another alert` | LOG | no |
| 107 / 108 | `strftime("%H:%M")` / `"%a %d %b %H:%M"` | LOG | no — English weekday/month abbreviations; fixed order |
| 112, 122 | lists joined with `", "` | LOG | no "and"; minor |

Logbook text is rendered server-side at query time; the describer can read
`hass.config.language`, not the viewer's language.

### frontend.py — browser-refresh persistent notification (2)

| Line | String | Seen in | Now |
|---|---|---|---|
| 111–115 | `The Alert Redux card is now version {version}. Refresh your browser (or, in the companion app, reload the page or clear its frontend cache) to start using it. Until then, dashboards may show an older card, or "Custom element not found".` | PN | no |
| 116 | `Alert Redux card updated` | PN title | no |

### portable.py — import problems (~17 + voluptuous text)

Shown to users via the `import` action: the `import_refused` exception's
`{problems}` placeholder (`describe_problems`, line 938–940: `"- {problem}"` lines)
and the dry-run response (`as_dict`: code/type/name/detail).

| Line | String | Now |
|---|---|---|
| 571–573 | `Problem.__str__`: `"{kind} '{name}': {code} ({detail})"` — kind is `alert`/`generator`/`file` (from `_TYPE_NAMES`, 141), code is a machine code (`invalid_file`, `invalid_definition`, `duplicate_in_file`, `exists`, `id_in_use`, `name_exists`, `kind_changed`, `entity_id_clash`, `unknown_group`, `unknown_generator`, `relationship_target`, plus flow error keys from validation.py) | no — **codes are shown raw**, not as sentences; the flow error codes have English text in strings.json that is not reused here |
| 222, 225, 231, 249 | `expected a number`, `expected a finite number`, `must not be negative` (×2) | no |
| 240–242 | `a duration's units are {units}` | no |
| 247 | `expected a duration` | no |
| 261 | `expected text` | no |
| 278, 284 | `expected a list`, `expected a list of triggers` | no |
| 291 | `reminder intervals must be positive` | no |
| 301, 305 | `a throttle is [count, minutes]`, `a throttle needs a whole count of at least 1 and positive minutes` | no |
| 699 | `use overwrite to replace it` | no |
| 729 | `a name is required` (name shown as `#N`) | no |
| 744 | `the id must be text` | no |
| 800 | `kind must be one of {kinds}` | no |
| 643, 848 | `str(err)` of `vol.Invalid` — **voluptuous's own English** (e.g. "extra keys not allowed @ data[...]", "required key not provided") as detail | no — can't be translated without mapping voluptuous errors |
| 748 | detail `"id"` for duplicate id | no |

### config_flow.py — placeholders built in Python (5)

| Line | String | Seen in | Now |
|---|---|---|---|
| 1392 | `Deleting this alert leaves their references to it broken.` | FORM: `{referrers}` placeholder in alert reconfigure descriptions ("Alerts that refer to this one: {referrers}") | no — **not in FUTURE.md** |
| 1783 | `Deleting it leaves their references broken.` | FORM: generator reconfigure `{referrers}` | no — **not in FUTURE.md** |
| 1402 | `f"{', '.join(names)}. {warning}"` / `"none."` | FORM `{referrers}` | no — sentence-building; docstring (1397–1401) explains it's in Python because translations can't be conditional |
| 1792 | `none` | FORM `{targets}` (generator reconfigure) | no |
| 1795 | `, and {n} more` | FORM `{targets}` | no — **plural-free count, English "and"** |
| 387, 465 | `unit_of_measurement="s"`, `"min"` | FORM number fields | no — unit abbreviations (HA itself usually leaves these as-is) |

Other config_flow points:
- `SelectOptionDict(label=…)` at 521–524 takes labels **from the translations** in
  `hass.config.language` (English fallback), for list-item dropdowns (propagation,
  mobile). Translatable, but follows the server's language, not the user's
  (documented in SPEC §12.5).
- `SelectOptionDict(label=subentry.title)` (545, 1022) — user data, fine.
- `async_create_entry(title="Alert Redux")` (206) — product name.
- No error codes outside strings.json; no hard-coded `errors` text.

### notifier/ — group name, notifier internals (1)

| Line | String | Seen in | Now |
|---|---|---|---|
| notifier/__init__.py:120 | `Fallback` (built-in FALLBACK_GROUP name) | ATTR `notifier_groups` of an alert using the fallback (notifications.py:133 → entity.py:582); card / more-info | no — **not in FUTURE.md** |
| notifier/repairs.py | issues use translation_key | REP | yes |
| notifier/__init__.py:287, members.py:67/128 | give-up/missing reasons | log only | n/a |

The notifier itself adds no notification text (titles/messages come from Alert
Redux), consistent with spec §9.1, apart from the `Fallback` name.

### sensor.py — generator sensor name (1)

| Line | String | Seen in | Now |
|---|---|---|---|
| 233 | `Alert Redux generator {name}` | NAME of each generator's sensor (`_attr_has_entity_name=True`, name set directly at 189/205) | no — **not in FUTURE.md**. Could become `translation_key` + `translation_placeholders={"name": …}` today. |

Summary sensors: names and priority states are translated (yes). Their attributes
are counts / entity IDs / priority keys, no prose. `summary.py` has no
user-facing text.

### generators.py — generator sensor `problems` attribute, default names (2)

| Line | String | Seen in | Now |
|---|---|---|---|
| 340–343 | `{entity_id}: the name template failed ({err}); using the default name` | ATTR `problems` on the generator sensor (sensor.py:229) | no — **not in FUTURE.md**; includes HA's TemplateError text |
| 330 | default generated alert name `f"{candidate.name} {generator name}"` | NAME of generated alerts | no text, but fixed **word order** |

### issues.py (1) — see (b) above

| 108 | `a deleted generator` | REP `{missing}` placeholder | no — **not in FUTURE.md** |

### entity.py, switch.py, proxies.py, model.py, sources.py, supersession.py, triggers.py, store.py, placement.py, exposure.py, definitions.py, labels.py, `__init__.py`

No other user-facing prose. entity.py's f-strings (`"{entity_id} message"`,
`"… template"`, etc., 917–2284) are log descriptions. Proxy switch name is the
alert's own name (switch.py:41). Exceptions all use translation keys.

---

## Separate category: voice / Assist (not planned for translation)

- **speech.py: ~26 spoken reply strings** (lines 189–293: "Acknowledged {name}.",
  "{n} alerts are firing: …", "Which one: … or …?", "How long should I snooze it
  for?" …), with English plural/verb agreement ("hasn't"/"haven't" 271, "One
  alert"/"{n} alerts" 284–285), an English list joiner with Oxford comma
  (`_join`, 296–302), plus an **English duration parser** (number words 95–118,
  "half an hour" regexes 135–136, courtesy words). Uses `readable_duration`.
- **voice.py: ~9 sentence templates** (lines 75–84) for the built-in intents, a
  fallback reply `"Couldn't {action} {name}."` (184, with English verbs at 198,
  233, 266), and errors spoken via `str(err)` (English).

## Separate category: LLM-facing text

- **llm.py:19–25** `PROMPT`: a 5-line English instruction to the Assist LLM API.
- **voice.py:192, 228, 259, 312**: 4 intent `description`s, exposed to LLMs as tool
  descriptions via `IntentTool` (llm.py:57). English is usual for LLM tool text;
  LLMs cope, so likely no translation needed, but note they're the only text the
  model sees about these tools.

---

## Summary

Untranslated user-facing strings, by file (voice/LLM excluded):

| File | Count | Notes |
|---|---|---|
| const.py | 13 | 7 default message templates, 2 markers, quiet title+heading, label name+description |
| notifications.py | 12 + strftime | throttle summary built from parts; quiet summary lines; `%a` weekday |
| logbook.py | 12 + strftime | `%a %d %b` English day/month |
| portable.py | ~17 + voluptuous messages + raw problem codes | |
| config_flow.py | 5 (+2 unit abbreviations) | `{referrers}` / `{targets}` placeholders |
| buttons.py | 2 | |
| button.py | 1 | proxy entity name |
| frontend.py | 2 | |
| messages.py | 1 function (4 unit words, English plural) | feeds `duration` everywhere |
| sensor.py | 1 | generator sensor name |
| generators.py | 1 (+ name word order) | `problems` attribute |
| issues.py | 1 | Repairs placeholder |
| notifier/__init__.py | 1 | `Fallback` group name |
| **Total** | **~70 strings + 2 strftime formats + voluptuous text** | |
| speech.py / voice.py | ~26 / ~13 | voice, not planned |
| llm.py / voice.py | 1 prompt / 4 descriptions | LLM-facing |

**Surprises (user-visible English that FUTURE.md's list misses):**
1. config_flow.py `{referrers}` / `{targets}` placeholder text ("Deleting this alert
   leaves their references to it broken.", "none.", ", and N more") — English inside
   otherwise-translated forms, including the Italian ones.
2. Entity names built in Python: proxy button `Snooze {name}` (button.py:46) and
   generator sensor `Alert Redux generator {name}` (sensor.py:233). Both could move
   to HA entity-name translations with placeholders now, without the 1.5.0
   infrastructure.
3. Repairs placeholder `a deleted generator` (issues.py:108) inside a translated issue.
4. Built-in group name `Fallback` (notifier/__init__.py:120) shown in alerts'
   `notifier_groups` attribute.
5. Generator sensor `problems` attribute text (generators.py:340).
6. The alerts label's description (const.py:39), stored in the label registry.
7. `strftime("%a …")` in notifications.py:375 and logbook.py:108 gives English day
   (and month) names and forces 24-hour time; needs locale-aware formatting.
8. Import problems show raw codes plus voluptuous's English messages, not only
   Alert Redux's own text; the flow error texts in strings.json aren't reused.
9. Template variables `priority`, `reason`, `end_reason` are untranslated codes that
   users may print in messages.

No missing translation keys; every exception and Repairs issue already uses
`translation_key`.
