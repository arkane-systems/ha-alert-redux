import { dump, load } from "js-yaml";
import { LitElement, css, html, nothing } from "lit";

import { describe, type Definition } from "./describe";
import { actionErrorText } from "./errors";
import "./dialog";
import { Localizer, common, type Phrases, type TextKey } from "./localize";
import { sharedStyles } from "./styles";
import type { HomeAssistant } from "./types";

/** What the alert_redux.export action returns (spec §16). */
interface ExportFile {
  alerts?: Definition[];
  generators?: Definition[];
}

type Mode = "summary" | "export" | "import";
type View = "summary" | "yaml";

const TITLES = {
  summary: "transfer.summary_title",
  export: "transfer.export_title",
  import: "transfer.import_title",
} as const satisfies Record<Mode, TextKey>;

/** The copy shortcut, for when the text could only be selected. */
const COPY_KEYS = /Mac|iPhone|iPad/.test(navigator.platform) ? "⌘C" : "Ctrl+C";

const messageOf = (err: unknown): string =>
  (err as { message?: string } | undefined)?.message ?? String(err);

/** Copy text; the clipboard API needs a secure context, so fall back to selecting. */
async function copyText(text: string, field?: HTMLTextAreaElement | null): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    field?.select();
    return document.execCommand("copy");
  }
}

function downloadText(text: string, filename: string): void {
  const url = URL.createObjectURL(new Blob([text], { type: "text/yaml" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  // In the document, and revoked once the browser has taken the download:
  // revoking it straight after the click can cancel it (Firefox, Safari).
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

/**
 * The admin card's dialogs for definitions (spec §13.2): the summary of an alert's
 * settings and the export of definitions (both made from the export action's
 * response), and the import of a file.
 */
export class AlertReduxTransferDialog extends LitElement {
  static properties = {
    hass: { attribute: false },
    mode: { type: String },
    entityId: { type: String },
    _yaml: { state: true },
    _file: { state: true },
    _view: { state: true },
    _error: { state: true },
    _busy: { state: true },
    _note: { state: true },
    _input: { state: true },
    _overwrite: { state: true },
    _result: { state: true },
  };

  declare hass?: HomeAssistant;
  declare mode: Mode;
  /** The alert or generator sensor to export; unset is every definition. */
  declare entityId?: string;
  declare _yaml: string;
  /** What the export action returned. */
  declare _file?: ExportFile;
  declare _view: View;
  declare _error?: string;
  declare _busy: boolean;
  /** A short confirmation, e.g. that the text was copied. */
  declare _note?: string;
  declare _input: string;
  declare _overwrite: boolean;
  declare _result?: string;

  static styles = [
    sharedStyles,
    css`
      textarea {
        box-sizing: border-box;
        width: 100%;
        min-height: 220px;
        resize: vertical;
        padding: 8px;
        border-radius: 8px;
        border: 1px solid var(--divider-color);
        background: var(--secondary-background-color, transparent);
        color: var(--primary-text-color);
        font: 0.8rem/1.4 var(--code-font-family, monospace);
      }
      .views {
        display: flex;
        gap: 6px;
      }
      button.chip-button[aria-pressed="true"] {
        border-color: transparent;
        background: var(--primary-color);
        color: var(--text-primary-color, #fff);
      }
      .hint {
        font-size: 0.85rem;
        color: var(--secondary-text-color);
      }
      pre {
        margin: 0;
        padding: 8px 10px;
        border-radius: 8px;
        white-space: pre-wrap;
        overflow-wrap: anywhere;
        font: 0.8rem/1.4 var(--code-font-family, monospace);
      }
      pre.error {
        background: color-mix(in srgb, var(--error-color, #db4437) 14%, transparent);
      }
      pre.result {
        background: color-mix(in srgb, var(--primary-text-color) 7%, transparent);
      }
      label.check {
        display: flex;
        align-items: center;
        gap: 8px;
      }
    `,
  ];

  private _localizer = new Localizer(this);

  constructor() {
    super();
    this.mode = "export";
    this._yaml = "";
    this._view = "yaml";
    this._busy = false;
    this._input = "";
    this._overwrite = false;
  }

  /** The dialog's text, in the user's language. */
  private get _p(): Phrases {
    return this._localizer.phrases;
  }

  connectedCallback(): void {
    super.connectedCallback();
    if (this.mode !== "import") {
      this._view = this.mode === "summary" ? "summary" : "yaml";
      void this._load();
    }
  }

  render() {
    const p = this._p;
    return html`
      <alert-redux-dialog .heading=${p.text(TITLES[this.mode])} @closed=${this._close}>
        ${this.mode === "import" ? this._renderImport() : this._renderExport()}
        <button slot="actions" @click=${this._close}>${common(this.hass, "close")}</button>
        ${this.mode === "import"
          ? html`
              <button slot="actions" ?disabled=${this._busy || !this._input.trim()} @click=${() => this._import(true)}>
                ${p.text("transfer.check")}
              </button>
              <button
                slot="actions"
                class="primary"
                ?disabled=${this._busy || !this._input.trim()}
                @click=${() => this._import(false)}
              >
                ${p.text("transfer.import")}
              </button>
            `
          : html`
              <button slot="actions" ?disabled=${!this._text()} @click=${this._copy}>
                ${this._note ?? common(this.hass, "copy")}
              </button>
              ${this._view === "yaml"
                ? html`<button slot="actions" class="primary" ?disabled=${!this._yaml} @click=${this._download}>
                    ${common(this.hass, "download")}
                  </button>`
                : nothing}
            `}
      </alert-redux-dialog>
    `;
  }

  private _renderExport() {
    const p = this._p;
    return html`
      ${this.mode === "summary"
        ? html`<div class="views">
            ${(["summary", "yaml"] as const).map(
              (view) => html`<button
                class="chip-button"
                aria-pressed=${this._view === view ? "true" : "false"}
                @click=${() => (this._view = view)}
              >
                ${p.text(view === "summary" ? "transfer.summary" : "transfer.definition")}
              </button>`,
            )}
          </div>`
        : nothing}
      ${this._error
        ? html`<pre class="error">${this._error}</pre>`
        : html`<textarea
            readonly
            aria-label=${p.text(TITLES[this.mode])}
            .value=${this._busy ? p.text("forms.loading") : this._text()}
          ></textarea>`}
      ${this._view === "yaml"
        ? html`<div class="hint">${p.text("transfer.export_hint")}</div>`
        : nothing}
    `;
  }

  private _renderImport() {
    const p = this._p;
    return html`
      <div class="hint">${p.text("transfer.import_hint")}</div>
      <textarea
        aria-label=${p.text("transfer.definitions")}
        placeholder="format: alert_redux&#10;version: 1&#10;alerts: []&#10;generators: []"
        .value=${this._input}
        @input=${(event: Event) => {
          this._input = (event.target as HTMLTextAreaElement).value;
          this._result = this._error = undefined;
        }}
      ></textarea>
      <input type="file" accept=".yaml,.yml,.json,text/yaml,application/json" @change=${this._chooseFile} />
      <label class="check">
        <input
          type="checkbox"
          .checked=${this._overwrite}
          @change=${(event: Event) =>
            (this._overwrite = (event.target as HTMLInputElement).checked)}
        />
        ${p.text("transfer.overwrite")}
      </label>
      ${this._error ? html`<pre class="error">${this._error}</pre>` : nothing}
      ${this._result ? html`<pre class="result">${this._result}</pre>` : nothing}
    `;
  }

  /** The text shown, copied, and downloaded. */
  private _text(): string {
    return this._view === "summary" ? this._summary() : this._yaml;
  }

  private _summary(): string {
    const p = this._p;
    return [
      ...(this._file?.alerts ?? []).map((definition) => describe(p, definition)),
      ...(this._file?.generators ?? []).map((definition) => describe(p, definition, true)),
    ].join("\n\n");
  }

  private async _load(): Promise<void> {
    if (!this.hass) return;
    this._busy = true;
    try {
      const result = await this.hass.callService(
        "alert_redux",
        "export",
        this.entityId ? { entity_id: this.entityId } : {},
        undefined,
        false,
        true,
      );
      const file = (result?.response ?? {}) as ExportFile;
      this._file = file;
      this._yaml = dump(file, { lineWidth: -1, noRefs: true });
    } catch (err) {
      this._error = await actionErrorText(this.hass, err);
    } finally {
      this._busy = false;
    }
  }

  private _copy = async (): Promise<void> => {
    const field = this.renderRoot.querySelector<HTMLTextAreaElement>("textarea");
    this._note = (await copyText(this._text(), field))
      ? common(this.hass, "copied")
      : this._p.text("transfer.press_to_copy", { keys: COPY_KEYS });
    window.setTimeout(() => (this._note = undefined), 2000);
  };

  private _download = (): void => {
    const day = new Date().toISOString().slice(0, 10);
    const name = this.entityId ? this.entityId.split(".").pop() : day;
    downloadText(this._yaml, `alert-redux-${name}.yaml`);
  };

  private _chooseFile = async (event: Event): Promise<void> => {
    const file = (event.target as HTMLInputElement).files?.[0];
    if (!file) return;
    this._input = await file.text();
    this._result = this._error = undefined;
  };

  /** Check the definitions (dryRun), or import them. */
  private async _import(dryRun: boolean): Promise<void> {
    if (!this.hass) return;
    this._error = this._result = undefined;
    let definitions: unknown;
    try {
      // JSON is YAML too, so either can be pasted.
      definitions = load(this._input);
    } catch (err) {
      this._error = this._p.text("transfer.invalid_yaml", { error: messageOf(err) });
      return;
    }
    this._busy = true;
    try {
      const result = await this.hass.callService(
        "alert_redux",
        "import",
        { definitions, overwrite: this._overwrite, dry_run: dryRun },
        undefined,
        false,
        true,
      );
      this._result = this._resultText((result?.response ?? {}) as Record<string, unknown>, dryRun);
    } catch (err) {
      this._error = await actionErrorText(this.hass, err);
    } finally {
      this._busy = false;
    }
  }

  private _resultText(response: Record<string, unknown>, dryRun: boolean): string {
    const p = this._p;
    const lines = [p.text(dryRun ? "transfer.checked" : "transfer.imported")];
    for (const [key, phrase] of [
      ["created", dryRun ? "transfer.would_create" : "transfer.created"],
      ["updated", dryRun ? "transfer.would_replace" : "transfer.replaced"],
      ["unchanged", "transfer.unchanged"],
    ] as const) {
      const items = (response[key] as { name: string }[] | undefined) ?? [];
      if (items.length) lines.push(p.text(phrase, { names: p.list(items.map((item) => item.name)) }));
    }
    return lines.join("\n");
  }

  private _close = (): void => {
    this.dispatchEvent(new CustomEvent("closed"));
  };
}

if (!customElements.get("alert-redux-transfer-dialog")) {
  customElements.define("alert-redux-transfer-dialog", AlertReduxTransferDialog);
}
