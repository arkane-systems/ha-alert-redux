import type { Phrases } from "./localize";
import type { HomeAssistant } from "./types";

/** A length of time, e.g. "less than a minute", "12 min", "3 h 5 min", "2 d 4 h". */
export function span(p: Phrases, ms: number): string {
  const minutes = Math.floor(Math.max(0, ms) / 60_000);
  if (minutes < 1) return p.text("time.less_than_a_minute");
  if (minutes < 60) return p.unit(minutes, "minute");
  const hours = Math.floor(minutes / 60);
  if (hours < 24) {
    return minutes % 60
      ? p.units([
          [hours, "hour"],
          [minutes % 60, "minute"],
        ])
      : p.unit(hours, "hour");
  }
  const days = Math.floor(hours / 24);
  return hours % 24
    ? p.units([
        [days, "day"],
        [hours % 24, "hour"],
      ])
    : p.unit(days, "day");
}

/** How long ago something started. */
export const elapsed = (p: Phrases, since: Date, now: number = Date.now()): string =>
  span(p, now - since.getTime());

/** How long until something happens, rounded up to the minute. */
export const remaining = (p: Phrases, until: Date, now: number = Date.now()): string =>
  span(p, Math.ceil((until.getTime() - now) / 60_000) * 60_000);

// Dates and times follow the user's Home Assistant settings, as the frontend's own
// do (its src/common/datetime): the language, 12 or 24 hours, the date format, and
// whether times are the browser's or the server's.

const formats = new Map<string, Intl.DateTimeFormat>();

/** A formatter, kept: they're slow to make, and there are only a few. */
function format(
  language: string | undefined,
  options: Intl.DateTimeFormatOptions,
): Intl.DateTimeFormat {
  const key = `${language}|${JSON.stringify(options)}`;
  let found = formats.get(key);
  if (!found) formats.set(key, (found = new Intl.DateTimeFormat(language, options)));
  return found;
}

/** The time zone times are shown in; undefined is the browser's. */
const timeZone = (hass: HomeAssistant | undefined): string | undefined =>
  hass?.locale?.time_zone === "server" ? hass.config?.time_zone : undefined;

function twelveHour(hass: HomeAssistant | undefined): boolean {
  const setting = hass?.locale?.time_format ?? "language";
  if (setting === "12" || setting === "24") return setting === "12";
  const language = setting === "system" ? undefined : hass?.locale?.language;
  return new Date(2023, 0, 1, 22).toLocaleString(language).includes("10");
}

const hourOptions = (hass: HomeAssistant | undefined): Intl.DateTimeFormatOptions => ({
  hour: "numeric",
  minute: "2-digit",
  hourCycle: twelveHour(hass) ? "h12" : "h23",
  timeZone: timeZone(hass),
});

/** A moment's date and time of day in a time zone, as numbers. */
function wallClock(date: Date, zone: string | undefined): Record<string, number> {
  const parts = format("en-US", {
    year: "numeric",
    month: "numeric",
    day: "numeric",
    hour: "numeric",
    minute: "numeric",
    second: "numeric",
    hourCycle: "h23",
    timeZone: zone,
  }).formatToParts(date);
  return Object.fromEntries(parts.map(({ type, value }) => [type, Number(value)]));
}

/** A time of day, or a date and time if it isn't today. */
export function clockTime(hass: HomeAssistant | undefined, date: Date): string {
  const now = wallClock(new Date(), timeZone(hass));
  const then = wallClock(date, timeZone(hass));
  const today = now.year === then.year && now.month === then.month && now.day === then.day;
  return format(hass?.locale?.language, {
    ...(today ? {} : { month: "short", day: "numeric" }),
    ...hourOptions(hass),
  }).format(date);
}

/** A date and time in full, to the second, for tooltips. */
export function fullTime(hass: HomeAssistant | undefined, date: Date): string {
  const language = hass?.locale?.language;
  const setting = hass?.locale?.date_format ?? "language";
  const day: Intl.DateTimeFormatOptions = { year: "numeric", month: "numeric", day: "numeric" };
  const time: Intl.DateTimeFormatOptions = { ...hourOptions(hass), second: "2-digit" };
  if (setting === "language") return format(language, { ...day, ...time }).format(date);
  const dates = format(setting === "system" ? undefined : language, {
    ...day,
    timeZone: timeZone(hass),
  });
  let shown = dates.format(date);
  if (setting === "DMY" || setting === "MDY" || setting === "YMD") {
    // The language's own numbers and separator, in the order the user chose.
    const parts = Object.fromEntries(
      dates
        .formatToParts(date)
        .reverse() // so that the first separator is the one kept
        .map(({ type, value }) => [type, value]),
    );
    const names = { D: parts.day, M: parts.month, Y: parts.year };
    shown = [...setting].map((letter) => names[letter as "D" | "M" | "Y"]).join(parts.literal);
  }
  return `${shown}, ${format(language, time).format(date)}`;
}

const pad = (value: number): string => String(value).padStart(2, "0");

/** Tomorrow at 08:00, in the form a datetime-local input takes. */
export function tomorrowMorning(hass: HomeAssistant | undefined): string {
  const now = wallClock(new Date(), timeZone(hass));
  const date = new Date(Date.UTC(now.year, now.month - 1, now.day + 1));
  return `${date.getUTCFullYear()}-${pad(date.getUTCMonth() + 1)}-${pad(date.getUTCDate())}T08:00`;
}

/**
 * The moment a datetime-local input's value names, in the time zone times are shown
 * in; an invalid date if it isn't one.
 */
export function inputTime(hass: HomeAssistant | undefined, value: string): Date {
  const zone = timeZone(hass);
  if (!zone) return new Date(value);
  const wanted = new Date(`${value}Z`).getTime();
  if (Number.isNaN(wanted)) return new Date(NaN);
  const offset = (time: number): number => {
    const w = wallClock(new Date(time), zone);
    return Date.UTC(w.year, w.month - 1, w.day, w.hour, w.minute, w.second) - time;
  };
  // The offset at the time itself, which can differ from the one at the first guess.
  return new Date(wanted - offset(wanted - offset(wanted)));
}
