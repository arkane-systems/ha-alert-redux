# Internationalization: the plan

*Drafted 2026-12-15 from `docs/FUTURE.md` ("Translating everything", issue #46,
milestone 1.5.0) and the three string maps beside this file. Decisions D1–D9
were made with the user the same day (below). This is the
working plan until it goes into the spec (§12.5, the decision log §19, and the
phase plan §20). Then the FUTURE.md entry comes out, and this file is kept only
as background, like `spec-notes.md`.*

## What we want

- **Every word Alert Redux shows can be translated** by people who aren't
  programmers. They add files: no build step, and no Python or TypeScript to
  touch.
- **A missing translation falls back to English, one string at a time.** It
  never becomes an error, a raw key, or a blank. A language that's 60% done can
  be merged and is useful.
- **English output doesn't change** while the machinery goes in. Today's tests,
  which check English text, are the regression suite.
- **Sentences are whole in every language.** Nothing is built from English
  fragments in English word order. Plurals, lists, durations, and times follow
  the language's rules, from CLDR (the Unicode locale data) on both sides:
  Babel in the backend, the browser's `Intl` in the cards.
- **Voice stays English** (spec §14.1; already decided), and so does the text
  only an LLM reads.
- **Languages are added on request**, or when someone sends a pull request for
  one. We don't build ahead for languages nobody has asked for.

## The layers

What a translator touches, per language, at the end:

| Layer | File | Read in | Status |
|---|---|---|---|
| What HA translates for an integration: forms, actions, errors, Repairs, entity names and states, selectors | `translations/<lang>.json` | HA's language for the server side; the user's profile language in the frontend | Done in 1.4.0 (Italian too) |
| Alert Redux's own text: default messages, `duration`, summaries, notification buttons, logbook, the refresh notification, import problems, and the cards | `phrases/<lang>.json` (new) | the backend: Alert Redux's language setting (D2), which defaults to HA's; the cards: the user's profile language | Phases 16 and 17 |

That's **two files per language**. Both are in the integration package, both
are JSON, and both start as a copy of `en.json`.

### Why our own file, not `strings.json`

hassfest allows only HA's own categories in `strings.json`, and the cards can
use HA's translations only for the keys HA defines. We could store our phrases
as fake `exceptions` entries, which would pass hassfest. But that bends what HA
means by them, and it would break the day HA validates them. A separate file is
honest and simple.

### One file for both the backend and the cards

`phrases/<lang>.json` has two sections, `backend` and `cards` (D6). The cards
get theirs from the backend with a websocket command (`alert_redux/phrases`,
like the existing `alert_redux/info`). It comes already merged with English,
for the language the card asks for (`hass.locale.language`). So:

- **one fallback implementation**, in Python, tested once;
- **no rebuild for a new language**: a translator's pull request is JSON only,
  so the Frontend CI check (the committed bundle must match a fresh build)
  doesn't affect them;
- the card **bundles English** for its first paint and for an older backend,
  and re-renders when the table arrives. The English is imported from
  `phrases/en.json` at build time, so English has one source. The table is
  cached per language for the life of the page.

The alternative is to bundle every language's card table into the JS. That
avoids the websocket call but makes every translation a code change. It's worth
revisiting only if the brief English first paint shows.

### The fallback chain

HA's language codes are tags like `it`, `pt-BR`, `zh-Hans`, `en-GB`. For each
key, we try the exact tag, then its base language (`pt-BR` → `pt`), then `en`.
HA's own translations already fall back to English per key (checked in
`homeassistant/helpers/translation.py`, which loads English first and lays the
language over it). Ours do the same, plus the base-language step, which HA
doesn't take.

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
  `two`, `few`, `many`, `other`). A language uses the ones its rules have, and
  `other` is required. The backend gets the category from Babel, and the cards
  get it from `Intl.PluralRules`. Both use CLDR, so a key means the same thing
  on both sides.
- **The default messages are Jinja templates**, as they are today, in their own
  section (`messages`). That section is checked as Jinja rather than for
  `{placeholders}`.
- **Only our sentences go in phrase files.** Unit names, weekday names, and the
  words that join lists come from CLDR, so translators don't write them.

### Plurals, durations, dates, and lists: Babel (D8)

The backend uses **Babel** (`babel>=` a floor, not an exact pin, so it can be
installed alongside other integrations that need it). It gives CLDR's rules for
every language, rather than a table of our own that would need a new rule,
written by us, for each language that arrives. Tried with Babel 2.18.0 on our
cases:

| | English | Italian | Polish |
|---|---|---|---|
| `duration` (units, joined in the `unit-narrow` list style) | 1 hour 5 minutes | 2 ore 22 minuti | 2 godziny i 22 minuty |
| "… ago" (`format_timedelta`, with a direction) | 12 minutes ago | 12 minuti fa | 12 minut temu |
| lists, "and" / "or" | A, B, and C / A or B | A, B e C / A o B | A, B i C / A lub B |
| weekday and 24-hour clock (`EHm` skeleton) | Tue 14:05 | mar 14:05 | wt., 14:05 |

The English column is today's output exactly. The costs:

- about a 10 MB download and 33 MB on disk, paid once per instance and shared
  with any other integration that needs Babel;
- about 12 ms to import;
- **Babel reads a language's data from disk the first time it's used**, so we
  load it in the executor, at setup and when the language changes. Otherwise
  HA's check for blocking calls in the event loop warns.
- To check in phase 16: what hassfest and HACS expect of a custom integration's
  requirements (a floor rather than an exact pin).

**Known gaps in Babel 2.18.0**, for languages we don't have yet. We'll work
around them when someone asks for one of these languages, not before; Babel may
fix them first. They're recorded in `docs/FUTURE.md`.

- **Chinese** (`zh`, `zh-Hans`, …) has no long-form duration units in Babel's
  data: `format_unit(5, "duration-minute", length="long")` gives
  "5 duration-minute". The short form ("5分钟") works.
- **Arabic** two-item lists repeat the second item:
  `format_list(["X", "Y"], style="unit-narrow", locale="ar")` gives "X وY وY".
  Lists of three are right.

## Phases (D1)

Infrastructure first, then translations. The infrastructure is two phases
rather than one, because the backend and the cards are each big enough to need
their own real-HA run.

### Before the feature: quick wins, as minor work

Each of these fixes something wrong today, in English or in Italian, and needs
none of the new machinery. Each is an ordinary issue-sized PR:

1. **The cards' error toasts.** HA's `callService` already shows a toast in the
   *user's* language from the exception's translation key. The main and admin
   cards then replace it with `err.message`, which is in the *server's*
   language (checked in the frontend's source; see `strings-map.md`). Drop the
   cards' own toast. In the transfer dialog, which turns HA's toast off,
   localize the error the same way HA does
   (`loadBackendTranslation("exceptions")`).
2. **Use HA's translations the cards already have:** the priority names on both
   cards (`formatEntityAttributeValue(entity, "priority")`), and "Acknowledged"
   and "No data" on the main card (`formatEntityState`). Italian appears at
   once.
3. **Entity names built in Python.** The proxy snooze button (`Snooze {name}`)
   and the generator sensor (`Alert Redux generator {name}`) become
   `translation_key` + `translation_placeholders`. The generator sensor gains a
   `generator_name` attribute, and the cards read it instead of stripping the
   English prefix (alerts.ts, admin card). Mind our own SOFA TIL: changing
   placeholders doesn't rename an entity until `_attr_name` is reset. Entity
   IDs don't move: the generator sensor's is set explicitly, and existing
   proxies keep theirs in the registry.
4. **The admin card's editor** has no labels for `title` and `page_size`.
   (Checked in HA's `hui-form-editor`: with no label of the card's own, it
   falls back to HA's translated generic label, "Title", and then to the
   field's name, "Page size". So `page_size` needed a clearer label and a
   helper, not a missing name.)
5. **Small bugs the maps found:** describe.ts writes "Turns on on:" / "Turns off
   on:", and "Press Ctrl+C to copy" is wrong on macOS.
6. **The edit forms' English placeholders.** These are `{referrers}`'s
   "Deleting this alert leaves their references to it broken.", "none.",
   "…, and N more", and the Repairs issue's "a deleted generator". They need
   phrases, so they wait for phase 16. They're listed here because they show
   English in the Italian forms today.

### Phase 16 — Alert Redux's own text, translatable (backend) (1.5.0 pre-release)

*Built: see the spec's §12.5 and its phase plan, which now hold it. Two
choices differ from the list below: a duration's units are joined, and "… ago"
is said, by phrases rather than Babel (whose unit list styles are missing in
many languages), and the logbook's lists say "and".*

- `phrases.py`: loading `phrases/*.json` once (in the executor), the fallback
  chain, and the Babel calls (plural category, duration, "… ago", lists, clock
  time, always 24-hour, D9), with the language's Babel data loaded in the
  executor. HA-free apart
  from the loader.
- `phrases/en.json` (`backend` section), with every string from sections 1 and
  2 of `strings-map.md` moved into it:
  - the default messages and their variants, and `readable_duration` (so the
    `duration` variable);
  - the throttling markers (translated, D4) and the throttling and quiet-hours
    summaries;
  - the notification buttons, the logbook, and the refresh notification;
  - import problems: a sentence per code, with voluptuous's own text kept as
    raw detail after a translated lead-in;
  - the edit forms' placeholders, the Repairs placeholder, and the generator
    sensor's `problems`;
  - the alerts label's description (new installs only, since it's stored once).
- **A new template variable, `priority_name`** (D3): the priority in the
  language, beside the raw `priority`, for messages, titles, and member data.
- **A new option, *Language for notifications and messages*** (D2), in the
  options flow. It defaults to Home Assistant's language, and offers the
  languages that have a phrase file. It decides the language of everything the
  backend writes: notifications, the default messages, `duration` and
  `priority_name`, the logbook, and the summaries. With the default, the
  language follows HA's, including a change made while running (HA's
  core-config-updated event). A language per notifier group is **[Deferred]**
  until someone asks.
- **The template variables follow the language** (D3). That includes users' own
  messages: on an Italian server, `{{ duration }}` becomes "1 ora 5 minuti".
  The release notes say so, and point to the option above and to
  `duration_seconds`.
- **The notifier stays free of Alert Redux's text** (spec §9.1). Its owner
  passes in the fallback group's name, as it does the store key and the issue
  domain.
- **Partial translations** (D5): `test_translation_matches_en` for HA's files
  is relaxed, and a matching test is added for phrase files. They check that
  there are no keys English doesn't have, the same placeholders, valid Jinja,
  and plural categories that the language's CLDR rules produce. They no longer
  require every key. When an English string's meaning changes, the same change
  updates each translation or deletes the key from it, so it falls back rather
  than going stale.
- Tests: a **pseudo-language** used only in tests (every phrase wrapped and
  accented). It renders every notification, summary, button, and logbook entry,
  and fails on any plain English left behind. The existing English tests,
  unchanged, are the regression suite.
- Real-HA run: English unchanged; then the server switched to a language with a
  deliberately partial phrase file, to see the fallback, and the option set
  against HA's language.

### Phase 17 — The cards, translatable (1.5.0 pre-release)

*Built: see the spec's §12.5 and its phase plan, which now hold it. Three
choices differ from the list below: English keeps the cards' own unit symbols
rather than CLDR's; the editors simply wait for the phrases, since Home
Assistant waits for `getConfigForm`; and the cards got tests of their own
(`npm test`) besides the key checks.*

- `frontend/src/localize.ts`: lookup with placeholders, `Intl.PluralRules`,
  `Intl.ListFormat` (`and` / `or`), and durations through `Intl.NumberFormat`'s
  units (or `Intl.DurationFormat` where every supported browser has it).
  English is bundled, and the table is fetched with `alert_redux/phrases`.
- Every string in sections 3 and 4 of `strings-map.md` moved into the `cards`
  section. HA's own `ui.common.*` words (Cancel, Close, Submit, Delete) go
  through `hass.localize` where they exist.
- **Dates and times follow HA's user settings**, not just the language: 12- or
  24-hour (`hass.locale.time_format`), the date format, and the server or local
  time zone setting, in `clockTime` and the tooltips.
- **describe.ts reworked**, not just extracted: one sentence template per line
  of the summary, with named placeholders, so each language orders its own
  sentences; locale decimals instead of `toFixed`.
- **The visual editors**: `getConfigForm` is static, with no `hass`, but HA
  calls its `computeLabel` and `computeHelper` with HA's `localize` as the
  second argument, which can read the frontend's language
  (`localize("ui.panel.lovelace.editor.card.generic.title")` is one
  check). The priority options in the main card's editor are built
  before any of that, so they need another way in.
- js-yaml's parser messages stay English, after a translated lead-in.
- The preview page gets `?lang=` (with the pseudo-language), to look at both
  cards in each language, and in languages with long words, for layout.
- Tests: the card's keys checked against `phrases/en.json` from the TypeScript
  source, like `test_skill`'s checks: every key the code uses exists, and every
  key in the file is used.
- Real-HA run: both cards in English, then in a partial language, on a desktop
  browser and in the companion app.

### Phase 18 — Italian, and the way in for translators (1.5.0)

*Italian's phrases were brought forward into 1.5.0-beta.3, for issue #46's
opener to test; the rest is still to do.*

- Italian for both sections of `phrases/it.json`, in the terms `it.json`
  already uses (*avviso*, *riconoscere*, *posticipare*, …). It's written with
  an AI model, as 1.4.0's was, and open to corrections.
- `docs/TRANSLATING.md`, linked from the README:
  - the two files to copy;
  - the placeholder and plural rules;
  - how to check a translation (`pytest`, and the preview page's `?lang=`);
  - what isn't translated (voice, LLM text);
  - that partial translations are welcome;
  - what happens to a translation when English changes;
  - that some languages need a Babel workaround first (`docs/FUTURE.md`).
- A GitHub issue template for "a new language or corrections".
- The spec's §12.5 rewritten for the finished design. The skill, README, and
  wiki updated: the `duration` and `priority_name` variables, the translated
  markers, and the language option.
- Real-HA run in Italian, end to end.
- Release 1.5.0, which closes the translation milestone. The images feature
  moves to the release after.

## Decisions

Made with the user on 2026-12-15:

- **D1. Phase shape:** quick wins as minor work first; then three phases, for
  the backend, the cards, and Italian with the translators' guide.
- **D2. Which language the backend writes in:** HA's language, plus one Alert
  Redux option, *Language for notifications and messages*, which defaults to
  HA's. This covers a household whose server is in English but who read
  Italian, or the reverse. A language per notifier group is **[Deferred]**:
  that would mean rendering each notification once per language in use.
- **D3. The template variables follow the language**, `duration` included,
  even in users' own messages. The escape hatches are D2's option and
  `duration_seconds`, and the release notes say so. A new `priority_name`
  variable gives the translated priority beside the raw `priority`.
- **D4. The throttling markers are translated.** People read them;
  automations should use the alert's events and attributes, as the docs
  already recommend.
- **D5. Partial translations are welcome**, in both files, including HA's
  `translations/<lang>.json`. This relaxes §12.5's rule that a translation has
  *exactly* English's strings. The new rule: no keys English doesn't have, the
  same placeholders, and a change to an English string's meaning either
  updates each translation or deletes the key from it.
- **D6. The cards' phrases are served by the backend**, not bundled, so a new
  language needs no build step.
- **D7. Releases:** phases 16 and 17 are 1.5.0 pre-releases, which HACS offers
  to people who opt in to betas, and phase 18 is 1.5.0. Pre-releases are
  SemVer's `1.5.0-beta.N` (tag `v1.5.0-beta.N`), settled at the first one
  (`1.5.0-beta.1`, the quick wins): it parses for HA's manifest check, orders
  before 1.5.0 and after the previous beta in HACS, and is a valid plugin
  version. Soak builds of minor work between phases can be pre-releases too.
- **D8. Babel**, with a minimum version rather than an exact pin. Workarounds
  for Babel's known gaps wait until someone asks for a language that needs
  them.
- **D9. Clock times in what the backend writes** (the quiet-hours summary, the
  logbook) are **24-hour in every language**, with Babel's `Hm` / `EHm`
  skeletons. The server can't know any reader's 12- or 24-hour preference;
  this keeps today's English unchanged ("14:05"), and it's most other
  languages' own style anyway. The cards follow each user's HA setting
  instead.

## Left as they are

- Voice: the Assist sentences, spoken replies, durations, and name matching
  (spec §14.1). The README shows how to add custom sentences in any language.
- LLM-facing text (`llm.py`'s prompt, the intent descriptions).
- Unit abbreviations on form fields (`s`, `min`), as HA leaves them.
- A generated alert's default name (`{entity} {generator}`): no words, only an
  order.
- Codes that are data, not text: `priority`, `reason`, `end_reason`, import
  problem codes in the dry-run response, YAML keys.
