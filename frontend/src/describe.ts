// A plain-text summary of an alert's or generator's settings, made from its exported
// definition (the alert_redux.export action's alerts and generators, spec §16), to
// copy when setting up a matching alert. Pure: no Home Assistant, no DOM. Each line
// is a whole phrase, so that each language can order its own sentences.
import type { Phrases, TextKey } from "./localize";

/** One definition as the export action returns it: its id, name, and stored data. */
export type Definition = { id?: string; name: string; kind: string } & Record<string, unknown>;

type Duration = Record<string, number>;

const PRIORITIES = {
  emergency: "settings.priority.emergency",
  critical: "settings.priority.critical",
  warning: "settings.priority.warning",
  notice: "settings.priority.notice",
  informational: "settings.priority.informational",
} as const satisfies Record<string, TextKey>;

const KINDS = {
  manual: "settings.kind.manual",
  state: "settings.kind.state",
  on_off: "settings.kind.on_off",
  threshold: "settings.kind.threshold",
  template: "settings.kind.template",
  alert_state: "settings.kind.alert_state",
  trigger: "settings.kind.trigger",
  event: "settings.kind.event",
} as const satisfies Record<string, TextKey>;

/** A code's phrase, or a code we don't know as it is. */
function named(p: Phrases, names: Record<string, TextKey>, code: string): string {
  return Object.keys(names).includes(code) ? p.text(names[code]) : code;
}

/** A duration object ({hours, minutes, seconds}) as words, e.g. "1 h 30 min". */
export function durationText(p: Phrases, value: unknown): string {
  if (value === null || typeof value !== "object") return String(value ?? "");
  const d = value as Duration;
  const seconds =
    (d.days ?? 0) * 86400 +
    (d.hours ?? 0) * 3600 +
    (d.minutes ?? 0) * 60 +
    (d.seconds ?? 0) +
    (d.milliseconds ?? 0) / 1000;
  if (seconds === 0) return p.unit(0, "second");
  const parts: Parameters<Phrases["units"]>[0] = [];
  let rest = seconds;
  for (const [size, unit] of [
    [86400, "day"],
    [3600, "hour"],
    [60, "minute"],
  ] as const) {
    const count = Math.floor(rest / size);
    if (count) parts.push([count, unit]);
    rest -= count * size;
  }
  if (rest) parts.push([rest, "second"]);
  return p.units(parts);
}

const list = (items: unknown): string[] => (Array.isArray(items) ? items.map(String) : []);

/** Clauses that can have commas of their own, set apart: "a, b; c". */
const clauses = (p: Phrases, items: string[]): string =>
  items.length
    ? items.reduceRight((rest, first) => p.text("settings.clauses", { first, rest }))
    : "";

/** A template or free text, kept to one line. */
const oneLine = (text: unknown): string => String(text).replace(/\s*\n\s*/g, " ").trim();

/** A trigger as its definition has it: data, not a sentence. */
function triggerText(trigger: unknown): string {
  if (trigger === null || typeof trigger !== "object") return String(trigger);
  const { trigger: platform, platform: legacy, ...rest } = trigger as Record<string, unknown>;
  const details = Object.entries(rest)
    .map(([key, value]) => `${key} ${typeof value === "string" ? value : JSON.stringify(value)}`)
    .join(", ");
  return `${platform ?? legacy ?? "trigger"}${details ? ` (${details})` : ""}`;
}

const triggersText = (p: Phrases, triggers: unknown): string =>
  clauses(p, Array.isArray(triggers) ? triggers.map(triggerText) : []);

/** What makes the alert fire, for each kind; null for kinds that say it elsewhere. */
function firesWhen(p: Phrases, d: Definition, generator: boolean): string[] {
  const entity = generator ? p.text("settings.target_entity") : String(d.entity_id ?? "");
  const lines: string[] = [];
  switch (d.kind) {
    case "manual":
      lines.push(p.text("settings.manual"));
      if (d.user_dismissable) lines.push(p.text("settings.dismissable"));
      // A duration is kept with the option off, but then it isn't used.
      if (d.ends_by_itself) {
        lines.push(
          d.duration
            ? p.text("settings.ends_by_itself_after", { duration: durationText(p, d.duration) })
            : p.text("settings.ends_by_itself"),
        );
      }
      return lines;
    case "state":
      lines.push(p.text("settings.state", { entity, state: String(d.target_state) }));
      break;
    case "template":
      lines.push(p.text("settings.template", { template: oneLine(d.template) }));
      break;
    case "alert_state":
      lines.push(
        p.text("settings.alert_state", {
          alert: generator ? p.text("settings.target_alert") : String(d.alert ?? ""),
          states: p.orList(list(d.alert_states)),
        }),
      );
      break;
    case "threshold":
      lines.push(thresholdText(p, d, entity));
      break;
    case "on_off":
      // Each side is a template, triggers, or both: then a trigger counts while
      // the template is true (spec §4.1).
      for (const side of ["on", "off"] as const) {
        const template = d[`${side}_template`] ? oneLine(d[`${side}_template`]) : "";
        const triggers = d[`${side}_triggers`] ? triggersText(p, d[`${side}_triggers`]) : "";
        if (triggers && template) {
          lines.push(p.text(`settings.turns_${side}_both`, { template, triggers }));
        } else if (triggers) {
          lines.push(p.text(`settings.turns_${side}_triggers`, { triggers }));
        } else if (template) {
          lines.push(p.text(`settings.turns_${side}_template`, { template }));
        }
      }
      break;
    case "trigger":
      lines.push(p.text("settings.triggers", { triggers: triggersText(p, d.triggers) }));
      break;
    case "event": {
      const event = String(d.event_type);
      lines.push(
        d.event_data && typeof d.event_data === "object"
          ? p.text("settings.event_with_data", { event, data: JSON.stringify(d.event_data) })
          : p.text("settings.event", { event }),
      );
      break;
    }
  }
  if (d.condition) lines.push(p.text("settings.only_while", { template: oneLine(d.condition) }));
  for (const key of ["delay_on", "delay_off", "no_data_grace"] as const) {
    if (d[key]) lines.push(p.text(`settings.${key}`, { duration: durationText(p, d[key]) }));
  }
  if (d.kind === "trigger" || d.kind === "event") {
    lines.push(
      d.duration
        ? p.text("settings.stays_firing", { duration: durationText(p, d.duration) })
        : p.text("settings.stays_firing_default"),
    );
  }
  return lines;
}

function thresholdText(p: Phrases, d: Definition, entity: string): string {
  const value = d.value_template
    ? p.text("settings.template_value", { template: oneLine(d.value_template) })
    : d.attribute
      ? p.text("settings.attribute_value", { entity, attribute: String(d.attribute) })
      : entity;
  // The limits can be templates, so they're shown as they're written.
  const maximum = oneLine(d.maximum);
  const minimum = oneLine(d.minimum);
  const condition =
    d.maximum !== undefined && d.minimum !== undefined
      ? p.text("settings.above_or_below", { value, maximum, minimum })
      : d.minimum !== undefined
        ? p.text("settings.below", { value, minimum })
        : p.text("settings.above", { value, maximum });
  const hysteresis = Number(d.hysteresis ?? 0);
  return hysteresis ? p.text("settings.hysteresis", { condition, hysteresis }) : condition;
}

function targetsText(p: Phrases, targets: unknown): string[] {
  if (targets === null || typeof targets !== "object") return [];
  const t = targets as Record<string, unknown>;
  const lines: string[] = [];
  for (const key of ["labels", "areas", "domains", "device_classes"] as const) {
    const items = list(t[key]);
    if (items.length) lines.push(p.text(`settings.target_${key}`, { items: p.list(items) }));
  }
  if (t.pattern) lines.push(p.text("settings.target_pattern", { pattern: String(t.pattern) }));
  const excluded = list(t.exclude);
  if (excluded.length) lines.push(p.text("settings.target_exclude", { items: p.list(excluded) }));
  return lines;
}

function relationshipText(p: Phrases, rel: unknown): string {
  const r = (rel ?? {}) as Record<string, unknown>;
  const name = String(r.alert ?? r.generator ?? "");
  const other = r.generator ? p.text("settings.other_generator", { name }) : name;
  if (r.propagation === "acknowledge") return p.text("settings.propagates_acknowledge", { other });
  if (r.propagation === "snooze") {
    const duration = durationText(p, r.snooze_duration);
    return p.text("settings.propagates_snooze", { other, duration });
  }
  return other;
}

function notificationLines(p: Phrases, d: Definition): string[] {
  const lines: string[] = [];
  const groups = list(d.notifier_groups);
  lines.push(
    d.notifier_groups === undefined
      ? p.text("settings.notifies_default")
      : groups.length
        ? p.text("settings.notifies", { groups: p.list(groups) })
        : p.text("settings.notifies_none"),
  );
  const gaps = list(d.reminder_schedule);
  lines.push(
    d.reminder_schedule === undefined
      ? p.text("settings.reminders_default")
      : gaps.length
        ? p.text("settings.reminders", { gaps: p.list(gaps) })
        : p.text("settings.reminders_none"),
  );
  if (d.throttle !== undefined) {
    const [count, minutes] = Array.isArray(d.throttle) ? d.throttle : [];
    lines.push(
      count
        ? p.plural("settings.throttle", count, { minutes })
        : p.text("settings.throttle_none"),
    );
  }
  return lines;
}

/** Return the text summary of a definition; generator is whether it is a generator's. */
export function describe(p: Phrases, d: Definition, generator = false): string {
  const kind = named(p, KINDS, d.kind);
  const lines: string[] = [
    p.text(generator ? "settings.heading_generator" : "settings.heading", { name: d.name, kind }),
  ];
  lines.push(
    p.text(
      d.acknowledgeable === false
        ? "settings.priority_not_acknowledgeable"
        : "settings.priority_acknowledgeable",
      { priority: named(p, PRIORITIES, String(d.priority ?? "warning")) },
    ),
  );
  if (d.latching) lines.push(p.text("settings.latching"));
  if (generator) {
    if (d.name_template) {
      lines.push(p.text("settings.alert_names", { template: oneLine(d.name_template) }));
    }
    const targets = targetsText(p, d.targets);
    lines.push(
      targets.length
        ? p.text("settings.targets", { targets: clauses(p, targets) })
        : p.text("settings.targets_none"),
    );
  } else if (d.subject_entity) {
    lines.push(p.text("settings.subject", { entity: String(d.subject_entity) }));
  }
  lines.push(
    ...firesWhen(p, d, generator).map((line, i) =>
      i ? `  ${line}` : p.text("settings.fires_when", { condition: line }),
    ),
  );
  for (const key of [
    "title",
    "message",
    "display_message",
    "reminder_title",
    "reminder_message",
    "done_title",
    "done_message",
  ] as const) {
    if (d[key]) lines.push(p.text(`settings.${key}`, { text: oneLine(d[key]) }));
  }
  lines.push(...notificationLines(p, d));
  const buttons = Array.isArray(d.buttons) ? d.buttons : [];
  if (buttons.length) {
    const labels = buttons.map((b: { label?: string; require_unlock?: boolean }) =>
      b.require_unlock
        ? p.text("settings.button_unlocked", { label: String(b.label) })
        : String(b.label),
    );
    lines.push(p.text("settings.buttons", { labels: p.list(labels) }));
  }
  if (d.button_snooze_duration) {
    const duration = durationText(p, d.button_snooze_duration);
    lines.push(p.text("settings.snooze_button", { duration }));
  }
  const relationships = Array.isArray(d.supersedes) ? d.supersedes : [];
  if (relationships.length) {
    const alerts = clauses(
      p,
      relationships.map((rel) => relationshipText(p, rel)),
    );
    lines.push(p.text("settings.supersedes", { alerts }));
  }
  if (d.proxy_switch && d.proxy_snooze_button) lines.push(p.text("settings.proxy_both"));
  else if (d.proxy_switch) lines.push(p.text("settings.proxy_switch"));
  else if (d.proxy_snooze_button) lines.push(p.text("settings.proxy_snooze"));
  return lines.join("\n");
}
