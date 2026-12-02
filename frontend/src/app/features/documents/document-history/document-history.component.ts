import { DatePipe } from '@angular/common';
import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  OnInit,
  computed,
  effect,
  input,
  signal,
  untracked,
} from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { Subject, catchError, debounceTime, of, switchMap, tap } from 'rxjs';

import { DocumentTemplate, GeneratedDocument } from '../../../core/models/document.model';
import { DocumentsService } from '../../../core/services/documents.service';
import { saveBlob } from '../../../core/utils/download';

/** Same page size as the backend (REST_FRAMEWORK.PAGE_SIZE). */
const PAGE_SIZE = 20;

/** History of generated documents with filters, pagination and download. */
@Component({
  selector: 'app-document-history',
  standalone: true,
  imports: [DatePipe, ReactiveFormsModule],
  templateUrl: './document-history.component.html',
  styleUrl: './document-history.component.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DocumentHistoryComponent implements OnInit {
  /** Templates for the filter select. */
  readonly templates = input<DocumentTemplate[]>([]);
  /** Incremented by the parent after a generation to reload the list. */
  readonly refreshKey = input(0);

  readonly documents = signal<GeneratedDocument[]>([]);
  readonly count = signal(0);
  readonly page = signal(1);
  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly downloadingIds = signal<ReadonlySet<number>>(new Set());
  readonly totalPages = computed(() => Math.max(1, Math.ceil(this.count() / PAGE_SIZE)));

  readonly filters;
  private readonly reload$ = new Subject<void>();

  constructor(
    private fb: FormBuilder,
    private documentsService: DocumentsService,
    private destroyRef: DestroyRef
  ) {
    this.filters = this.fb.nonNullable.group({
      template: '',
      created_after: '',
      created_before: '',
      search: '',
    });

    // Reload when the parent signals a new document (skip the initial value).
    effect(() => {
      if (this.refreshKey() > 0) {
        untracked(() => {
          this.page.set(1);
          this.reload();
        });
      }
    });
  }

  ngOnInit(): void {
    // switchMap cancels a pending request when filters change again.
    this.reload$
      .pipe(
        tap(() => {
          this.loading.set(true);
          this.error.set(null);
        }),
        switchMap(() => {
          const { template, created_after, created_before, search } = this.filters.getRawValue();
          return this.documentsService
            .list({
              page: this.page(),
              template: template ? Number(template) : undefined,
              created_after,
              created_before,
              search: search.trim(),
            })
            .pipe(catchError(() => of(null)));
        }),
        takeUntilDestroyed(this.destroyRef)
      )
      .subscribe((response) => {
        this.loading.set(false);
        if (!response) {
          this.error.set("Impossible de charger l'historique. Vérifiez les filtres puis réessayez.");
          return;
        }
        this.documents.set(response.results);
        this.count.set(response.count);
      });

    this.filters.valueChanges
      .pipe(debounceTime(300), takeUntilDestroyed(this.destroyRef))
      .subscribe(() => {
        this.page.set(1);
        this.reload();
      });

    this.reload();
  }

  reload(): void {
    this.reload$.next();
  }

  goToPage(page: number): void {
    this.page.set(page);
    this.reload();
  }

  clearFilters(): void {
    this.filters.reset();
  }

  get hasFilters(): boolean {
    return Object.values(this.filters.getRawValue()).some((value) => value !== '');
  }

  isDownloading(document: GeneratedDocument): boolean {
    return this.downloadingIds().has(document.id);
  }

  download(document: GeneratedDocument): void {
    this.setDownloading(document.id, true);
    this.documentsService.download(document).subscribe({
      next: ({ blob, filename }) => {
        this.setDownloading(document.id, false);
        saveBlob(blob, filename);
      },
      error: () => {
        this.setDownloading(document.id, false);
        this.error.set('Le téléchargement a échoué. Réessayez dans un instant.');
      },
    });
  }

  /**
   * "nom_client : Dupont · montant : 1500" for a compact summary, in the
   * order of the template variables (PostgreSQL jsonb does not keep key order).
   */
  summary(document: GeneratedDocument): string {
    const order = this.templates().find((t) => t.id === document.template)?.variables ?? [];
    const names = Object.keys(document.values).sort((a, b) => {
      const rank = (name: string) => (order.includes(name) ? order.indexOf(name) : order.length);
      return rank(a) - rank(b);
    });
    return names.map((name) => `${name} : ${document.values[name]}`).join(' · ');
  }

  private setDownloading(id: number, active: boolean): void {
    this.downloadingIds.update((ids) => {
      const next = new Set(ids);
      if (active) {
        next.add(id);
      } else {
        next.delete(id);
      }
      return next;
    });
  }
}
