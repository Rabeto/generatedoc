import { HttpErrorResponse } from '@angular/common/http';
import {
  ChangeDetectionStrategy,
  Component,
  computed,
  effect,
  input,
  output,
  signal,
  untracked,
} from '@angular/core';
import {
  AbstractControl,
  FormControl,
  FormGroup,
  ReactiveFormsModule,
  ValidationErrors,
  Validators,
} from '@angular/forms';

import {
  DocumentTemplate,
  GeneratedDocument,
  GenerationErrorBody,
} from '../../../core/models/document.model';
import { DocumentsService } from '../../../core/services/documents.service';
import { TemplatesService } from '../../../core/services/templates.service';
import { saveBlob } from '../../../core/utils/download';
import { VARIABLE_PATTERN, humanizeVariable } from '../../../core/utils/variables';

/** Same limit as the backend (MAX_VALUE_LENGTH). */
const MAX_VALUE_LENGTH = 2_000;

function notBlank(control: AbstractControl<string>): ValidationErrors | null {
  return control.value?.trim() ? null : { required: true };
}

/** One part of the live preview: plain text, a filled value or a missing one. */
interface PreviewPart {
  text: string;
  kind: 'text' | 'value' | 'missing';
}

/**
 * Dynamic form built from the variables of the selected template:
 * one required control per variable, live preview, generation and download.
 */
@Component({
  selector: 'app-generate-document',
  standalone: true,
  imports: [ReactiveFormsModule],
  templateUrl: './generate-document.component.html',
  styleUrl: './generate-document.component.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class GenerateDocumentComponent {
  readonly template = input.required<DocumentTemplate>();
  readonly generated = output<GeneratedDocument>();

  /**
   * One FormControl per variable, rebuilt whenever another template is
   * selected. A computed (synchronous) keeps the FormGroup and the rendered
   * fields always in sync, even on the very first render.
   */
  readonly form = computed(() => {
    const controls: Record<string, FormControl<string>> = {};
    for (const name of this.template().variables) {
      controls[name] = new FormControl('', {
        nonNullable: true,
        validators: [notBlank, Validators.maxLength(MAX_VALUE_LENGTH)],
      });
    }
    return new FormGroup(controls);
  });
  readonly generating = signal(false);
  readonly downloading = signal(false);
  readonly error = signal<string | null>(null);
  readonly lastDocument = signal<GeneratedDocument | null>(null);

  /** Current values of the form, mirrored into a signal for the preview. */
  private readonly values = signal<Record<string, string>>({});
  /** Live preview of the final text, recomputed on every keystroke. */
  readonly preview = computed(() => this.buildPreview(this.template().content, this.values()));

  readonly label = humanizeVariable;

  constructor(
    private templatesService: TemplatesService,
    private documentsService: DocumentsService
  ) {
    // New form: reset the state and follow its values (unsubscribed on change).
    effect(
      (onCleanup) => {
        const form = this.form();
        untracked(() => {
          this.values.set(form.getRawValue());
          this.error.set(null);
          this.lastDocument.set(null);
        });
        const subscription = form.valueChanges.subscribe(() => this.values.set(form.getRawValue()));
        onCleanup(() => subscription.unsubscribe());
      },
      { allowSignalWrites: true }
    );
  }

  generate(): void {
    const form = this.form();
    if (form.invalid) {
      form.markAllAsTouched();
      return;
    }
    this.generating.set(true);
    this.error.set(null);
    this.lastDocument.set(null);

    this.templatesService.generate(this.template().id, form.getRawValue()).subscribe({
      next: (document) => {
        this.generating.set(false);
        this.lastDocument.set(document);
        this.generated.emit(document);
        this.download(document);
      },
      error: (error: HttpErrorResponse) => {
        this.generating.set(false);
        this.applyGenerationError(error, form);
      },
    });
  }

  download(document: GeneratedDocument): void {
    this.downloading.set(true);
    this.documentsService.download(document).subscribe({
      next: ({ blob, filename }) => {
        this.downloading.set(false);
        saveBlob(blob, filename);
      },
      error: () => {
        this.downloading.set(false);
        this.error.set(
          'Le document a été généré mais le téléchargement a échoué. ' +
            'Vous pouvez le retrouver dans l\'historique ci-dessous.'
        );
      },
    });
  }

  /** Clear the values to fill the same template for another client. */
  reset(): void {
    this.form().reset();
    this.lastDocument.set(null);
    this.error.set(null);
  }

  private applyGenerationError(
    error: HttpErrorResponse,
    form: FormGroup<Record<string, FormControl<string>>>
  ): void {
    const body = (error.status === 400 ? error.error : null) as GenerationErrorBody | null;
    const values = body?.values;
    const missing = values && !Array.isArray(values) ? values.missing ?? [] : [];
    if (missing.length) {
      for (const name of missing) {
        form.controls[name]?.setErrors({ required: true });
        form.controls[name]?.markAsTouched();
      }
      this.error.set('Certaines variables sont manquantes : complétez les champs signalés.');
    } else if (error.status === 404) {
      this.error.set("Ce modèle n'existe plus. Rechargez la page pour mettre la liste à jour.");
    } else {
      this.error.set('La génération a échoué. Réessayez dans un instant.');
    }
  }

  private buildPreview(content: string, values: Record<string, string>): PreviewPart[] {
    const parts: PreviewPart[] = [];
    let last = 0;
    for (const match of content.matchAll(VARIABLE_PATTERN)) {
      const index = match.index ?? 0;
      if (index > last) {
        parts.push({ text: content.slice(last, index), kind: 'text' });
      }
      const value = values[match[1]]?.trim();
      parts.push(value ? { text: value, kind: 'value' } : { text: match[1], kind: 'missing' });
      last = index + match[0].length;
    }
    if (last < content.length) {
      parts.push({ text: content.slice(last), kind: 'text' });
    }
    return parts;
  }
}
