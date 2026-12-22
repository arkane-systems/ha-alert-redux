// The cards' own text in the user's language (spec §12.5). The phrases come from
// the backend, already laid over English (the alert_redux/phrases command), so a
// new language needs no rebuild. English is bundled, for the first paint and for a
// backend that can't answer. What isn't a sentence comes from the browser's Intl:
// plural categories, units, and lists.
import type { LitElement, ReactiveController } from "lit";

import { cards as ENGLISH_TABLE } from "../../custom_components/alert_redux/phrases/en.json";
import type { HomeAssistant } from "./types";

type Table = { [key: string]: string | Table };
type Values = Record<string, string | number>;

/** The dotted keys of a table's plural phrases, or of its others. */
type Keys<T, Plural extends boolean> = {
  [K in keyof T & string]: T[K] extends string
    ? Plural extends true
      ? never
      : K
    : T[K] extends { other: string }
      ? Plural extends true
        ? K
        : never
      : `${K}.${Keys<T[K], Plural>}`;
}[keyof T & string];

/** A phrase's key, checked against phrases/en.json when compiling. */
export type TextKey = Keys<typeof ENGLISH_TABLE, false>;
export type PluralKey = Keys<typeof ENGLISH_TABLE, true>;

type Unit = "week" | "day" | "hour" | "minute" | "second";

/**
 * English keeps the unit symbols the cards have always used: CLDR's short English
 * is "3 hr" and "2 days".
 */
const ENGLISH_UNITS: Partial<Record<Unit, string>> = {
  day: "d",
  hour: "h",
  minute: "min",
  second: "s",
};

const PLACEHOLDER = /\{(\w+)\}/g;

function find(table: Table, key: string): string | Table | undefined {
  let node: string | Table | undefined = table;
  for (const part of key.split(".")) {
    if (typeof node !== "object") return undefined;
    node = node[part];
  }
  return node;
}

/** A language's phrases, and Intl's formatting in that language. */
export class Phrases {
  readonly language: string;
  private _table: Table;
  private _english: boolean;

  constructor(language: string, table: Table) {
    this.language = language;
    this._table = table;
    this._english = language.split("-")[0] === "en";
  }

  /** A phrase with its {placeholders} filled in. Values aren't scanned again. */
  text(key: TextKey, values: Values = {}): string {
    return fill(this._phrase(key), values);
  }

  /** A phrase whose values can be markup (Lit templates), as a list to render. */
  rich(key: TextKey, values: Record<string, unknown>): unknown[] {
    // split() with a group gives text and placeholder names by turns.
    return this._phrase(key)
      .split(PLACEHOLDER)
      .map((part, i) => (i % 2 ? (values[part] ?? `{${part}}`) : part));
  }

  /** The form of a plural phrase for a count, filled in; {count} is the count. */
  plural(key: PluralKey, count: number, values: Values = {}): string {
    const own = find(this._table, key);
    const forms = (typeof own === "object" ? own : find(ENGLISH_TABLE, key)) as Record<
      string,
      string
    >;
    const form = forms[new Intl.PluralRules(this.language).select(count)] ?? forms.other;
    return fill(form, { count, ...values });
  }

  private _phrase(key: TextKey): string {
    const own = find(this._table, key);
    // English beneath: the card can be newer than the backend that sent the table.
    return typeof own === "string" ? own : String(find(ENGLISH_TABLE, key) ?? key);
  }

  /** An amount of a unit, e.g. "5 min", or with long, "1 week". */
  unit(amount: number, unit: Unit, unitDisplay: "short" | "long" = "short"): string {
    const options = { maximumFractionDigits: 3, useGrouping: false };
    const symbol = this._english && unitDisplay === "short" ? ENGLISH_UNITS[unit] : undefined;
    if (symbol) {
      return `${new Intl.NumberFormat(this.language, options).format(amount)} ${symbol}`;
    }
    return new Intl.NumberFormat(this.language, {
      ...options,
      style: "unit",
      unit,
      unitDisplay,
    }).format(amount);
  }

  /** Units, largest first, put together: "3 h 5 min". */
  units(parts: [number, Unit][]): string {
    return parts
      .map(([amount, unit]) => this.unit(amount, unit))
      .reduce((larger, smaller) => this.text("time.two_units", { larger, smaller }));
  }

  /** Items one after another, as after a colon: "A, B, C" in English. */
  list(items: string[]): string {
    // Elsewhere the "and" list, which every language has a sound form of.
    return new Intl.ListFormat(this.language, {
      type: this._english ? "unit" : "conjunction",
    }).format(items);
  }

  orList(items: string[]): string {
    return new Intl.ListFormat(this.language, { type: "disjunction" }).format(items);
  }
}

function fill(phrase: string, values: Values): string {
  return phrase.replace(PLACEHOLDER, (whole, name: string) =>
    name in values ? String(values[name]) : whole,
  );
}

export const ENGLISH = new Phrases("en", ENGLISH_TABLE);

/** After a failure (the integration isn't loaded, or is too old), wait this long. */
const RETRY_MS = 60_000;

const loaded = new Map<string, Phrases>();
const pending = new Map<string, Promise<void>>();
const failed = new Map<string, number>();
const listeners = new Set<() => void>();
let lastHass: HomeAssistant | undefined;

/** Fetch a language's phrases, once for the life of the page. Never fails. */
function load(hass: HomeAssistant, language: string): Promise<void> {
  let request = pending.get(language);
  if (request) return request;
  if (Date.now() - (failed.get(language) ?? -Infinity) < RETRY_MS) return Promise.resolve();
  request = (async () => {
    try {
      const result = await hass.callWS<{ language: string; phrases: Table }>({
        type: "alert_redux/phrases",
        language,
      });
      loaded.set(language, new Phrases(result.language, result.phrases));
      for (const listener of listeners) listener();
    } catch {
      failed.set(language, Date.now());
    } finally {
      pending.delete(language);
    }
  })();
  pending.set(language, request);
  return request;
}

/**
 * The phrases in the user's language if they're here, and English meanwhile, with
 * a Localizer's host rendered again when they arrive.
 */
export function phrasesFor(hass: HomeAssistant | undefined): Phrases {
  if (!hass) return ENGLISH;
  lastHass = hass;
  const language = hass.locale?.language ?? "en";
  if (language === "en") return ENGLISH;
  const phrases = loaded.get(language);
  if (!phrases) void load(hass, language);
  return phrases ?? ENGLISH;
}

/**
 * The frontend's hass, for what has none of its own: the card editors' forms and
 * the card picker, which are asked for before there's a card.
 */
export function currentHass(): HomeAssistant | undefined {
  const root = document.querySelector("home-assistant") as { hass?: HomeAssistant } | null;
  return root?.hass ?? lastHass;
}

/** The user's phrases, waiting for them if need be. */
export async function loadPhrases(hass: HomeAssistant | undefined): Promise<Phrases> {
  const language = hass?.locale?.language ?? "en";
  if (hass && language !== "en" && !loaded.has(language)) await load(hass, language);
  return phrasesFor(hass);
}

/** Gives an element the user's phrases, and renders it again when they arrive. */
export class Localizer implements ReactiveController {
  private _host: LitElement & { hass?: HomeAssistant };

  constructor(host: LitElement & { hass?: HomeAssistant }) {
    this._host = host;
    host.addController(this);
  }

  get phrases(): Phrases {
    return phrasesFor(this._host.hass);
  }

  hostConnected(): void {
    listeners.add(this._changed);
  }

  hostDisconnected(): void {
    listeners.delete(this._changed);
  }

  // Named, so that a card that skips renders for unrelated changes of hass sees
  // that this is something else.
  private _changed = (): void => this._host.requestUpdate("phrases", null);
}

/** Whether what decides the cards' language and formats changed with hass. */
export const localeChanged = (old: HomeAssistant, hass: HomeAssistant): boolean =>
  old.locale !== hass.locale ||
  old.localize !== hass.localize ||
  old.config?.time_zone !== hass.config?.time_zone;

/** Home Assistant's own words for common buttons, with the English beneath. */
const COMMON = {
  cancel: "Cancel",
  close: "Close",
  copied: "Copied",
  copy: "Copy",
  delete: "Delete",
  disable: "Disable",
  download: "Download",
  edit: "Edit",
  enable: "Enable",
  submit: "Submit",
} as const;

export const common = (hass: HomeAssistant | undefined, word: keyof typeof COMMON): string =>
  hass?.localize?.(`ui.common.${word}`) || COMMON[word];
