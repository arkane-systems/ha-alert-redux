// Tests of the cards' text and times in the user's language (npm test). They need no
// browser: Lit is only a type here.
import assert from "node:assert/strict";
import { test } from "node:test";

import { cards } from "../../custom_components/alert_redux/phrases/en.json";
import { describe, durationText, type Definition } from "../src/describe";
import { clockTime, fullTime, inputTime, span } from "../src/format";
import { ENGLISH, Phrases, loadPhrases, localeChanged, phrasesFor } from "../src/localize";
import type { HomeAssistant } from "../src/types";
import { PSEUDO_LANGUAGE, englishLeft, pseudo } from "./pseudo";

const PSEUDO = new Phrases(PSEUDO_LANGUAGE, pseudo(cards));
const MINUTE = 60_000;
/** Intl puts narrow no-break spaces in times. */
const plain = (text: string): string => text.replace(/[\u202f\u00a0]/g, " ");

const hassWith = (locale: HomeAssistant["locale"], extra: object = {}): HomeAssistant =>
  ({ states: {}, locale, config: { time_zone: "America/Chicago" }, ...extra }) as HomeAssistant;

test("English durations are what they always were", () => {
  assert.equal(span(ENGLISH, 0), "less than a minute");
  assert.equal(span(ENGLISH, 12 * MINUTE), "12 min");
  assert.equal(span(ENGLISH, 60 * MINUTE), "1 h");
  assert.equal(span(ENGLISH, 185 * MINUTE), "3 h 5 min");
  assert.equal(span(ENGLISH, 52 * 60 * MINUTE), "2 d 4 h");
  assert.equal(span(ENGLISH, 48 * 60 * MINUTE), "2 d");
  assert.equal(durationText(ENGLISH, { hours: 1, minutes: 30, seconds: 1.5 }), "1 h 30 min 1.5 s");
  assert.equal(durationText(ENGLISH, {}), "0 s");
  assert.equal(ENGLISH.unit(1, "week", "long"), "1 week");
});

test("other languages take CLDR's units, decimals, and lists", () => {
  const it = new Phrases("it", {});
  assert.equal(plain(span(it, 185 * MINUTE)), "3 h 5 min");
  assert.equal(plain(durationText(it, { seconds: 1.5 })), "1,5 s");
  assert.equal(it.list(["A", "B", "C"]), "A, B e C");
  assert.equal(it.orList(["A", "B"]), "A o B");
  assert.equal(ENGLISH.list(["A", "B", "C"]), "A, B, C");
});

test("plurals follow the language's rules", () => {
  const pl = new Phrases("pl", {
    main: { disabled: { one: "{count} jeden", few: "{count} kilka", other: "{count} wiele" } },
  });
  assert.equal(pl.plural("main.disabled", 1), "1 jeden");
  assert.equal(pl.plural("main.disabled", 3), "3 kilka");
  assert.equal(pl.plural("main.disabled", 5), "5 wiele");
  // Not in the table: English's forms.
  assert.equal(pl.plural("main.hidden", 3), "3 alerts hidden by the filters");
  assert.equal(ENGLISH.plural("main.hidden", 1), "1 alert hidden by the filters");
});

test("values fill placeholders, and aren't scanned themselves", () => {
  assert.equal(
    ENGLISH.text("settings.template", { template: "{{ x }} {template}" }),
    "This template is true: {{ x }} {template}",
  );
  const bold = { bold: true };
  assert.deepEqual(ENGLISH.rich("admin.delete_alert", { name: bold }), [
    "This deletes ",
    bold,
    ". Its history stays in the logbook.",
  ]);
});

test("a missing phrase is English", () => {
  assert.equal(new Phrases("it", {}).text("main.snooze"), "Snooze");
});

test("times follow the user's 12 or 24 hours, and time zone", () => {
  const now = new Date();
  now.setUTCHours(18, 5, 0, 0);
  const time = (locale: HomeAssistant["locale"]) =>
    // Away from today or not, the time of day comes last.
    plain(clockTime(hassWith({ time_zone: "server", ...locale }), now));
  const chicago = plain(
    new Intl.DateTimeFormat("en-US", {
      hour: "numeric",
      minute: "2-digit",
      timeZone: "America/Chicago",
    }).format(now),
  );
  assert.ok(time({ language: "en" }).endsWith(chicago));
  assert.ok(time({ language: "en", time_format: "24" }).endsWith("13:05") ||
    time({ language: "en", time_format: "24" }).endsWith("12:05"));
  assert.match(time({ language: "de", time_format: "12" }), /PM$/);
});

test("full times follow the date format", () => {
  const date = new Date("2026-12-21T18:05:09Z");
  const full = (locale: HomeAssistant["locale"]) =>
    plain(fullTime(hassWith({ language: "en", time_zone: "server", ...locale }), date));
  assert.equal(full({}), "12/21/2026, 12:05:09 PM");
  assert.equal(full({ date_format: "DMY" }), "21/12/2026, 12:05:09 PM");
  assert.equal(full({ date_format: "YMD", time_format: "24" }), "2026/12/21, 12:05:09");
  assert.equal(full({ language: "de", date_format: "YMD" }), "2026.12.21, 12:05:09");
});

test("an entered time is in the time zone shown", () => {
  const server = hassWith({ language: "en", time_zone: "server" });
  assert.equal(inputTime(server, "2026-12-21T08:00").toISOString(), "2026-12-21T14:00:00.000Z");
  assert.equal(inputTime(server, "2026-07-01T08:00").toISOString(), "2026-07-01T13:00:00.000Z");
  // Either side of the clocks going forward (2026-03-08, 02:00).
  assert.equal(inputTime(server, "2026-03-08T01:30").toISOString(), "2026-03-08T07:30:00.000Z");
  assert.equal(inputTime(server, "2026-03-08T03:30").toISOString(), "2026-03-08T08:30:00.000Z");
  const local = hassWith({ language: "en", time_zone: "local" });
  assert.equal(
    inputTime(local, "2026-12-21T08:00").getTime(),
    new Date("2026-12-21T08:00").getTime(),
  );
  assert.ok(Number.isNaN(inputTime(server, "nonsense").getTime()));
});

test("phrases are fetched once, with English meanwhile", async () => {
  let calls = 0;
  const hass = hassWith(
    { language: "it" },
    {
      callWS: async (message: { type: string; language: string }) => {
        calls += 1;
        assert.deepEqual(message, { type: "alert_redux/phrases", language: "it" });
        return { language: "it", phrases: { main: { snooze: "Posticipa" } } };
      },
    },
  );
  assert.equal(phrasesFor(hass), ENGLISH);
  assert.equal((await loadPhrases(hass)).text("main.snooze"), "Posticipa");
  assert.equal(phrasesFor(hass).text("main.snooze"), "Posticipa");
  assert.equal(calls, 1);
});

test("a backend that can't answer leaves English, and isn't asked every time", async () => {
  let calls = 0;
  const hass = hassWith(
    { language: "fr" },
    {
      callWS: async () => {
        calls += 1;
        throw { code: "unknown_command" };
      },
    },
  );
  assert.equal(await loadPhrases(hass), ENGLISH);
  assert.equal(await loadPhrases(hass), ENGLISH);
  assert.equal(calls, 1);
});

test("a change of the user's settings is a reason to render", () => {
  const old = hassWith({ language: "en" });
  assert.equal(localeChanged(old, { ...old, states: {} }), false);
  assert.equal(localeChanged(old, { ...old, locale: { language: "it" } }), true);
});

const D = { hours: 1, minutes: 5 };
const X = "sensor.x";
const FULL = {
  latching: true,
  condition: "{{ x }}",
  delay_on: D,
  delay_off: D,
  no_data_grace: D,
  title: "x",
  message: "x",
  display_message: "x",
  reminder_title: "x",
  reminder_message: "x",
  done_title: "x",
  done_message: "x",
  notifier_groups: [X],
  reminder_schedule: [10, 30],
  throttle: [2, 10],
  buttons: [{ label: "x" }, { label: "x", require_unlock: true }],
  button_snooze_duration: D,
  supersedes: [
    { alert: X, propagation: "acknowledge" },
    { generator: X, propagation: "snooze", snooze_duration: D },
    { alert: X },
  ],
  proxy_switch: true,
  proxy_snooze_button: true,
};
const TRIGGER = { trigger: "x" };
const DEFINITIONS: Omit<Definition, "name">[] = [
  { kind: "manual", ends_by_itself: true, duration: D, user_dismissable: true, ...FULL },
  { kind: "manual", ends_by_itself: true, acknowledgeable: false, notifier_groups: [] },
  { kind: "state", entity_id: X, target_state: "x", proxy_switch: true, reminder_schedule: [] },
  { kind: "template", template: "x", proxy_snooze_button: true, throttle: [] },
  { kind: "alert_state", alert: X, alert_states: ["x", "x"], subject_entity: X },
  { kind: "threshold", entity_id: X, attribute: "x", maximum: 3, minimum: 1, hysteresis: 0.5 },
  { kind: "threshold", value_template: "x", maximum: 3 },
  { kind: "threshold", entity_id: X, minimum: 1, priority: "emergency" },
  { kind: "on_off", on_template: "x", off_triggers: [TRIGGER, TRIGGER] },
  { kind: "on_off", on_triggers: [TRIGGER], off_template: "x" },
  { kind: "on_off", on_template: "x", on_triggers: [TRIGGER], off_template: "x", off_triggers: [TRIGGER] },
  { kind: "trigger", triggers: [TRIGGER], duration: D, ...FULL },
  { kind: "event", event_type: "x", event_data: { x: 1 } },
  { kind: "event", event_type: "x" },
];
const TARGETS = {
  labels: ["x"],
  areas: ["x"],
  domains: ["x"],
  device_classes: ["x"],
  pattern: "x",
  exclude: [X],
};

test("a settings summary has no English left in another language", () => {
  for (const definition of DEFINITIONS) {
    const d = { name: "x", ...definition } as Definition;
    for (const text of [
      describe(PSEUDO, d),
      describe(PSEUDO, d, true),
      describe(PSEUDO, { ...d, name_template: "x", targets: TARGETS }, true),
    ]) {
      assert.deepEqual(englishLeft(text, [X]), [], text);
    }
  }
});

test("a settings summary in English", () => {
  const d = {
    name: "Low",
    kind: "threshold",
    priority: "notice",
    name_template: "{{ entity }} low",
    targets: { labels: ["a", "b"], domains: ["sensor"] },
    maximum: 30,
    minimum: 5,
    hysteresis: 0.5,
    throttle: [1, 10],
  } as Definition;
  assert.equal(
    describe(ENGLISH, d, true),
    [
      "Low (generator of threshold alert)",
      "Priority: notice, acknowledgeable",
      "Alert names: {{ entity }} low",
      "Targets: labels: a, b; domains: sensor",
      "Fires when: the target entity is above 30 or below 5 (ends 0.5 inside the limit)",
      "Notifies: the default groups",
      "Reminders: the default schedule",
      "Throttle: at most 1 per 10 min",
    ].join("\n"),
  );
});
