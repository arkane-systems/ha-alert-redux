# Internationalization: the plan (draft)

*Drafted 2026-12-15 from `docs/FUTURE.md` ("Translating everything", issue #46,
milestone 1.5.0) and the three string maps beside this file. A working draft:
once the decisions at the end are made, it goes into the spec (§12.5, the
decision log §19, and the phase plan §20), the FUTURE.md entry comes out, and
this file is kept only as background, like `spec-notes.md`.*

## What we want

- **Every word Alert Redux shows can be translated**, by people who aren't
  programmers, by adding files, with no build step and no Python or TypeScript
  to touch.
- **A missing translation falls back to English, one string at a time**, never
  to an error, a raw key, or a blank. A language that's 60% done can be merged
  and is useful.
- **English output doesn't change** while the machinery goes in. Today's tests,
  which check English text, are the regression suite.
- **Sentences are whole in every language.** Nothing is built from English
  fragments in English word order; plurals, lists, durations, and times follow
  the language's rules.
- **Voice stays English** (spec §14.1; already decided), and so does the text
  only an LLM reads.

## The three layers

What a translator touches, per language, at the end:

| Layer | File | Read in | Status |
|---|---|---|---|
| What HA translates for an integration: forms, actions, errors, Repairs, entity names and states, selectors | `translations/<lang>.json` | HA's language for the server side, the user's profile language in the frontend | Done in 1.4.0 (Italian too) |
| Alert Redux's own text: default messages, `duration`, summaries, notification buttons, logbook, the refresh notification, import problems, and the cards | `phrases/<lang>.json` (new) | the server's language for the backend; the user's profile language for the cards | Phases 16 and 17 |

That's **two files per language**, both in the integration package, both JSON,
both starting as a copy of `en.json`.

### Why our own file, not `strings.json`

hassfest allows only HA's own categories in `strings.json`, and the cards can't
use HA's translations for anything but the keys HA defines. Storing our phrases
as fake `exceptions` entries would pass hassfest but bends HA's meaning and
would break the day HA validates them. A separate file is honest and simple.

### One file for both the backend and the cards

`phrases/<lang>.json` has two sections, `backend` and `cards`. The cards get
theirs from the backend with a websocket command (`alert_redux/phrases`, like
the existing `alert_redux/info`), already merged with English, for the
language the card asks for (`hass.locale.language`). So:

- **one fallback implementation**, in Python, tested once;
- **no rebuild for a new language**: a translator's pull request is JSON only,
  and the Frontend CI check (committed bundle = fresh build) doesn't bite them;
- the card **bundles English** (imported from `phrases/en.json` at build time,
  so English has one source) for its first paint and for an older backend, and
  re-renders when the table arrives. The table is cached per language for the
  page's life.

The alternative, bundling every language's card table into the JS, avoids the
websocket call but makes every translation a code change. Worth revisiting
only if the brief English first paint shows.

### The fallback chain

HA's language codes are tags like `it`, `pt-BR`, `zh-Hans`, `en-GB`. For each
key: the exact tag, then its base language (`pt-BR` → `pt`), then `en`. HA's
own translations already fall back to English per key (checked in
`homeassistant/helpers/translation.py`: English is loaded first and overlaid);
ours do the same, plus the base-language step, which HA doesn't take.

### What a phrase looks like

```json
{
  "backend": {
    "messages": {
      "on": "{{ name }} is firing.",
      "reminder": "{{ name }} is still firing ({{ duration }})."
    },
    "throttle": {
      "summary_fired": {
        "one": "Fired once while throttled, most recently {ago}",
        "other": "Fired {count}× while throttled, most recently {ago}"
      }
    },
    "units": {
      "minute": { "one": "{count} minute", "other": "{count} minutes" }
    }
  },
  "cards": {
    "hidden_by_filters": {
      "one": "{count} alert hidden by the filters",
      "other": "{count} alerts hidden by the filters"
    }
  }
}
```

- **Placeholders** are `{name}`, as in HA's translations.
- **Plurals** are objects keyed by CLDR plural categories (`zero`, `one`,
  `two`, `few`, `many`, `other`); a language uses the ones its rules have.
  `other` is required.
- **The default messages are Jinja templates**, as today, in their own section
  (`messages`), which is checked as Jinja rather than for `{placeholders}`.
- **Lists, durations, and clock times** have small patterns of their own
  (`list.and`, `units.*`, `clock`), so no code assumes English order.

### Plural rules without a dependency

The cards use `Intl.PluralRules`. Python has no equivalent in the standard
library; Babel would add one (and locale-aware dates) but is a sizeable
requirement for a dozen rules. The proposal: a small table of CLDR plural rules
in `phrases.py` for the languages we have, with "`one` for 1, else `other`" as
the default, and a test that fails when a phrase file uses a category its
language's rule never produces (which catches a Polish file arriving without
its rule). Weekday names, the only date words the backend writes, go in the
phrase file.

## Phases

Your instinct, infrastructure first and translations second, holds. The
infrastructure is two phases rather than one, because the backend and the cards
are each big enough to need their own real-HA run.

### Before the feature: quick wins, as minor work

Each fixes something wrong today, in English or in Italian, needs none of the
new machinery, and is an ordinary issue-sized PR:

1. **The cards' error toasts.** HA's `callService` already shows a toast in the
   *user's* language from the exception's translation key; the main and admin
   cards then replace it with `err.message`, in the *server's* language
   (checked in the frontend's source, see `strings-map.md`). Drop the cards'
   own toast; in the transfer dialog (which turns HA's off), localize the error
   the same way HA does (`loadBackendTranslation("exceptions")`).
2. **Use HA's translations the cards already have:** the priority names on both
   cards (`formatEntityAttributeValue(entity, "priority")`), and "Acknowledged"
   and "No data" on the main card (`formatEntityState`). Italian appears at once.
3. **Entity names built in Python** — the proxy snooze button (`Snooze {name}`)
   and the generator sensor (`Alert Redux generator {name}`) — become
   `translation_key` + `translation_placeholders`. The generator sensor gains a
   `generator_name` attribute, and the cards read it instead of stripping the
   English prefix (alerts.ts, admin card). Mind our own TIL: changing
   placeholders doesn't rename an entity until `_attr_name` is reset. Entity IDs
   don't move (the generator sensor's is set explicitly; existing proxies keep
   theirs in the registry).
4. **The admin card's editor** has no labels for `title` and `page_size`.
5. **Small bugs the maps found:** describe.ts writes "Turns on on:" / "Turns off
   on:"; "Press Ctrl+C to copy" is wrong on macOS.
6. **The edit forms' English placeholders** (`{referrers}`'s "Deleting this
   alert leaves their references to it broken.", "none.", "…, and N more", and
   the Repairs issue's "a deleted generator"). These need phrases, so they wait
   for phase 16, but they're listed here because they show English in the
   Italian forms today.

### Phase 16 — Alert Redux's own text, translatable (backend)

- `phrases.py`: loading `phrases/*.json` once (in the executor), the fallback
  chain, plurals, durations, lists, clock times; HA-free apart from the loader.
- `phrases/en.json` (`backend` section), with every string from sections 1 and
  2 of `strings-map.md` moved into it: default messages and their variants,
  `readable_duration` (so the `duration` variable), the throttling and
  quiet-hours summaries, the notification buttons, the logbook, the refresh
  notification, import problems (a sentence per code; voluptuous's own text
  stays as raw detail after a translated lead-in), the edit forms'
  placeholders, the Repairs placeholder, the generator sensor's `problems`, and
  the alerts label's description (new installs only, since it's stored once).
- **The notifier stays free of Alert Redux's text** (spec §9.1): the fallback
  group's name is passed in by its owner, as the store key and issue domain are.
- The language follows HA's (`hass.config.language`), including a change made
  while running (HA's core-config-updated event), subject to decision D2.
- Tests: a test like `test_translation_matches_en` for phrase files (no stale
  keys, same placeholders, Jinja parses, plural categories valid for the
  language); a **pseudo-language** used only in tests (every phrase wrapped and
  accented) that renders every notification, summary, button, and logbook entry
  and fails on any plain English left behind; the existing English tests,
  unchanged, as the regression suite.
- Real-HA run: English unchanged; then the server switched to a language with a
  deliberately partial phrase file, to see the fallback.

### Phase 17 — The cards, translatable

- `frontend/src/localize.ts`: lookup with placeholders, `Intl.PluralRules`,
  `Intl.ListFormat` (`and` / `or`), durations through the `units` patterns (or
  `Intl.DurationFormat` where every supported browser has it), English bundled,
  the table fetched with `alert_redux/phrases`.
- Every string in sections 3 and 4 of `strings-map.md` moved into the `cards`
  section; HA's own `ui.common.*` words (Cancel, Close, Submit, Delete) through
  `hass.localize` where they exist.
- **Dates and times follow HA's user settings**, not just the language: 12/24
  hour (`hass.locale.time_format`), date format, and the server-or-local time
  zone setting, in `clockTime` and the tooltips.
- **describe.ts reworked**, not just extracted: one sentence template per line
  of the summary, with named placeholders, so each language orders its own
  sentences; locale decimals instead of `toFixed`.
- js-yaml's parser messages stay English, after a translated lead-in.
- The preview page gets `?lang=` (with the pseudo-language), to look at both
  cards in each language and in long-word languages for layout.
- Tests: the card's keys checked against `phrases/en.json` from the TypeScript
  source (every key used exists; every key exists for a reason), like
  `test_skill`'s checks.
- Real-HA run: both cards in English, then in a partial language, on a desktop
  browser and the companion app.

### Phase 18 — Italian, and the way in for translators

- Italian for both sections of `phrases/it.json`, in the terms `it.json`
  already uses (*avviso*, *riconoscere*, *posticipare*, …), written with an AI
  model, as 1.4.0's was, and open to corrections.
- `docs/TRANSLATING.md` (linked from the README): the two files to copy, the
  placeholder and plural rules, how to check a translation (`pytest`, the
  preview page's `?lang=`), what isn't translated (voice, LLM text), and what
  happens to a translation when English changes.
- A GitHub issue template for "a new language or corrections".
- The spec's §12.5 rewritten for the finished design; the skill, README, and
  wiki updated (the `duration` variable, the markers, the language option if
  D2 adds one).
- Real-HA run in Italian, end to end.
- Release: 1.5.0, with the translation milestone closed (see D7).

## Decisions to make

**D1. The phase shape above:** quick wins as minor work now; then backend,
cards, and Italian with the translator guide, as three phases. *Recommended.*

**D2. Which language the backend writes in.** Notifications, the logbook, and
the default messages are written once, on the server, for whoever receives
them. Options:

- (a) HA's language only.
- (b) HA's language, plus one Alert Redux option, *Language for notifications
  and messages* (default: Home Assistant's), for a household whose server is in
  English but who read Italian, or the reverse. *Recommended:* cheap, and it is
  also the escape hatch for D3.
- (c) A language per notifier group, since groups map to people. Renders each
  notification once per language in use; best long-term, but more change in the
  notifier's path. Suggest **[Deferred]** until someone asks.

**D3. The template variables follow the language.** `duration` ("1 hour 5
minutes") would become "1 ora 5 minuti" on an Italian server, *including in the
user's own custom messages*. That's what most people would want, but it changes
existing output for anyone on a non-English server who wrote English messages.
`duration_seconds` already exists for anyone who wants it raw, and D2's option
covers the rest. *Recommended: follow the language; say so in the release notes.*
A translated `priority_name` beside the raw `priority` would be a small
addition.

**D4. The throttling markers.** `[Throttling starts]` / `[Throttling ends]`:
translate them (*recommended*: they're read by people, and automations have the
alert's events and attributes), or keep them fixed in every language so
automations can match the text.

**D5. Partial translations.** Allow a language to be merged with gaps, falling
back to English per string, in both files, including HA's
`translations/<lang>.json`. That relaxes today's rule (§12.5: a translation has
*exactly* `en.json`'s strings) to: no keys English doesn't have, the same
placeholders, and a change to an English string's meaning either updates every
translation or **deletes** the key from them (so they fall back, rather than
going stale). *Recommended*: it's what makes contributions easy, and what makes
"once people start submitting, more will follow" true.

**D6. Card phrases served by the backend** (above), rather than bundled.
*Recommended*, for the no-build-step path.

**D7. Releases.** Each phase ends in a release (spec §20). Options: phases 16
and 17 as 1.5.0 pre-releases (HACS offers them to people who opt in to betas)
and 1.5.0 at the end of phase 18; or 1.5.0 / 1.6.0 / 1.7.0. Either way, the
images feature (also milestone 1.5.0) moves to the release after.

**D8. No Babel**: our own small plural-rule table (above). *Recommended.*

## Left as they are

- Voice: the Assist sentences, spoken replies, durations, and name matching
  (spec §14.1). The README shows custom sentences in any language.
- LLM-facing text (`llm.py`'s prompt, intent descriptions).
- Unit abbreviations on form fields (`s`, `min`), as HA leaves them.
- A generated alert's default name (`{entity} {generator}`): no words, only an
  order.
- Codes that are data, not text: `priority`, `reason`, `end_reason`, import
  problem codes in the dry-run response, YAML keys.
