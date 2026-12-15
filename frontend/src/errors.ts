import type { HomeAssistant } from "./types";

/** What an action's failure carries: HA's error, with its translation if it has one. */
interface ActionError {
  message?: string;
  translation_domain?: string;
  translation_key?: string;
  translation_placeholders?: Record<string, string>;
}

/**
 * An action's error, in the user's language where it has a translation, as Home
 * Assistant's own error toast shows it. The error's `message` was rendered by the
 * backend in the server's language, so it's only the fallback.
 *
 * Only needed where a call turns HA's toast off (`notifyOnError` false) to show the
 * error itself; otherwise HA has already shown it, and showing it again would
 * replace the user's language with the server's.
 */
export async function actionErrorText(
  hass: HomeAssistant | undefined,
  err: unknown,
): Promise<string> {
  const error = (err ?? {}) as ActionError;
  const fallback = error.message ?? String(err);
  const domain = error.translation_domain;
  if (!hass?.loadBackendTranslation || !domain || !error.translation_key) return fallback;
  try {
    const localize = await hass.loadBackendTranslation("exceptions", domain);
    const text = localize(
      `component.${domain}.exceptions.${error.translation_key}.message`,
      error.translation_placeholders,
    );
    return text || fallback;
  } catch {
    return fallback;
  }
}
