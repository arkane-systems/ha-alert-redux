// The pseudo-language (spec §12.5): every phrase wrapped in ⟦…⟧, accented, and made
// longer, so that English left behind and tight layouts both show. The tests and
// the preview page (?lang=pseudo) use it, with Russian's plurals, units, and dates.
export const PSEUDO_LANGUAGE = "ru";

const FROM = "aeiouyAEIOUYcnsz";
const TO = "áéíóúýÁÉÍÓÚÝçñšž";

const accent = (text: string): string =>
  text.replace(/[a-z]/gi, (char) => TO[FROM.indexOf(char)] ?? char);

/** A phrase, or a table of them, in the pseudo-language. */
export function pseudo<T>(value: T): T {
  if (typeof value === "string") {
    const text = value
      .split(/(\{\w+\})/)
      .map((part, i) => (i % 2 ? part : accent(part)))
      .join("");
    return `⟦${text}${"~".repeat(Math.ceil(value.length / 4))}⟧` as T;
  }
  return Object.fromEntries(
    Object.entries(value as object).map(([key, item]) => [key, pseudo(item)]),
  ) as T;
}

/** The English words in a text, outside phrases and the test's own data. */
export function englishLeft(text: string, data: string[] = []): string[] {
  let left = [...data].sort((a, b) => b.length - a.length).reduce((t, d) => t.replaceAll(d, ""), text);
  for (let shorter = ""; (shorter = left.replace(/⟦[^⟦⟧]*⟧/g, "")) !== left; ) left = shorter;
  return left.match(/[A-Za-z]{2,}/g) ?? [];
}
