import { HttpErrorResponse } from '@angular/common/http';
import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  effect,
  input,
  output,
  signal,
  viewChild,
} from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import {
  AbstractControl,
  FormBuilder,
  FormControl,
  ReactiveFormsModule,
  ValidationErrors,
  Validators,
} from '@angular/forms';
import { map, startWith } from 'rxjs';

import { DocumentTemplate } from '../../../core/models/document.model';
import { TemplatesService } from '../../../core/services/templates.service';
import { extractVariables } from '../../../core/utils/variables';

/** Same limits as the backend serializer. */
const MAX_NAME_LENGTH = 255;
const MAX_CATEGORY_LENGTH = 100;
const MAX_CONTENT_LENGTH = 50_000;

/** Reject values made only of spaces (Validators.required accepts them). */
function notBlank(control: AbstractControl<string>): ValidationErrors | null {
  return control.value?.trim() ? null : { required: true };
}

/** Create or edit a template, with variable insertion and live detection. */
@Component({
  selector: 'app-template-form',
  standalone: true,
  imports: [ReactiveFormsModule],
  templateUrl: './template-form.component.html',
  styleUrl: './template-form.component.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class TemplateFormComponent {
  /** Template to edit, or null to create a new one. */
  readonly template = input<DocumentTemplate | null>(null);
  readonly saved = output<DocumentTemplate>();
  readonly cancelled = output<void>();

  private readonly contentRef = viewChild.required<ElementRef<HTMLTextAreaElement>>('contentInput');

  readonly form;
  readonly variableName = new FormControl('', {
    nonNullable: true,
    validators: [Validators.pattern(/^\w+$/)],
  });
  readonly variables;
  readonly saving = signal(false);
  readonly serverError = signal<string | null>(null);
  readonly contentPlaceholder =
    'Je soussigné {{ nom_client }}, domicilié à {{ adresse }}, reconnais devoir ' +
    'la somme de {{ montant }} euros à la date du {{ date }}.';

  constructor(
    private fb: FormBuilder,
    private templatesService: TemplatesService
  ) {
    this.form = this.fb.nonNullable.group({
      name: ['', [notBlank, Validators.maxLength(MAX_NAME_LENGTH)]],
      category: ['', Validators.maxLength(MAX_CATEGORY_LENGTH)],
      content: ['', [notBlank, Validators.maxLength(MAX_CONTENT_LENGTH)]],
    });

    const content = this.form.controls.content;
    this.variables = toSignal(
      content.valueChanges.pipe(
        startWith(content.value),
        map((value) => extractVariables(value))
      ),
      { initialValue: [] as string[] }
    );

    // Fill the form whenever another template is selected for editing.
    effect(() => {
      const template = this.template();
      this.form.reset({
        name: template?.name ?? '',
        category: template?.category ?? '',
        content: template?.content ?? '',
      });
      this.serverError.set(null);
    });
  }

  get isEdit(): boolean {
    return this.template() !== null;
  }

  /** "{{ name }}" as displayed in badges and inserted in the text. */
  token(name: string): string {
    return `{{ ${name} }}`;
  }

  /** Insert {{ name }} at the cursor position (or replace the selection). */
  insertVariable(name: string = this.variableName.value.trim()): void {
    if (!name || !/^\w+$/.test(name)) {
      this.variableName.markAsTouched();
      return;
    }
    const textarea = this.contentRef().nativeElement;
    const control = this.form.controls.content;
    const value = control.value;
    const start = textarea.selectionStart ?? value.length;
    const end = textarea.selectionEnd ?? value.length;
    const token = this.token(name);

    control.setValue(value.slice(0, start) + token + value.slice(end));
    control.markAsDirty();
    this.variableName.reset();

    // Put the cursor right after the inserted variable.
    const caret = start + token.length;
    setTimeout(() => {
      textarea.focus();
      textarea.setSelectionRange(caret, caret);
    });
  }

  submit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }
    this.saving.set(true);
    this.serverError.set(null);

    const payload = this.form.getRawValue();
    const template = this.template();
    const request$ = template
      ? this.templatesService.update(template.id, payload)
      : this.templatesService.create(payload);

    request$.subscribe({
      next: (savedTemplate) => {
        this.saving.set(false);
        this.saved.emit(savedTemplate);
      },
      error: (error: HttpErrorResponse) => {
        this.saving.set(false);
        this.applyServerErrors(error);
      },
    });
  }

  /** Show DRF field errors under the matching inputs. */
  private applyServerErrors(error: HttpErrorResponse): void {
    const body = error.status === 400 ? error.error : null;
    let mapped = false;
    if (body && typeof body === 'object') {
      for (const [field, control] of Object.entries(this.form.controls)) {
        const messages = body[field];
        if (Array.isArray(messages) && messages.length) {
          control.setErrors({ server: messages.join(' ') });
          control.markAsTouched();
          mapped = true;
        }
      }
    }
    if (!mapped) {
      this.serverError.set("L'enregistrement a échoué. Réessayez dans un instant.");
    }
  }
}
