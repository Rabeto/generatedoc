import { Component } from '@angular/core';

/**
 * =====================================================================
 *  TODO CANDIDAT — Écran "Modèles de documents"
 * =====================================================================
 *
 * À implémenter :
 *   1. Liste des templates de l'organisation courante (appel GET à
 *      l'API que vous aurez créée dans apps/documents côté backend).
 *   2. Formulaire de création/édition d'un template :
 *        - un champ "nom"
 *        - une zone de texte pour le contenu, avec un moyen d'insérer
 *          des variables au format {{ nom_variable }} (un simple
 *          bouton qui insère le texte à la position du curseur suffit
 *          pour ce test).
 *        - affichage en direct des variables détectées dans le texte
 *          (regex `/{{\\s*([\\w]+)\\s*}}/g` par exemple).
 *   3. Bouton "Générer un document" sur chaque template, qui redirige
 *      vers /documents avec le template pré-sélectionné (ou ouvre une
 *      modale — libre à vous).
 *
 * Un service Angular dédié (ex: TemplatesService) pour les appels HTTP
 * est recommandé, à créer dans ce même dossier ou dans core/.
 */

import { DatePipe } from '@angular/common';
import { ChangeDetectionStrategy, DestroyRef, OnInit, computed, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { Subject, catchError, debounceTime, distinctUntilChanged, of, switchMap, tap } from 'rxjs';

import { DocumentTemplate } from '../../core/models/document.model';
import { TemplatesService } from '../../core/services/templates.service';
import { TemplateFormComponent } from './template-form/template-form.component';

/** Same page size as the backend (REST_FRAMEWORK.PAGE_SIZE). */
const PAGE_SIZE = 20;

@Component({
  selector: 'app-templates',
  standalone: true,
  imports: [DatePipe, ReactiveFormsModule, TemplateFormComponent],
  templateUrl: './templates.component.html',
  styleUrl: './templates.component.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class TemplatesComponent implements OnInit {
  readonly templates = signal<DocumentTemplate[]>([]);
  readonly count = signal(0);
  readonly page = signal(1);
  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly notice = signal<string | null>(null);

  /** Form panel: closed, creating (null) or editing a template. */
  readonly formOpen = signal(false);
  readonly editing = signal<DocumentTemplate | null>(null);

  readonly search = new FormControl('', { nonNullable: true });
  readonly totalPages = computed(() => Math.max(1, Math.ceil(this.count() / PAGE_SIZE)));

  private readonly reload$ = new Subject<void>();

  constructor(
    private templatesService: TemplatesService,
    private router: Router,
    private destroyRef: DestroyRef
  ) {}

  ngOnInit(): void {
    // switchMap cancels a pending request when a newer one starts
    // (fast typing in the search box never shows stale results).
    this.reload$
      .pipe(
        tap(() => {
          this.loading.set(true);
          this.error.set(null);
        }),
        switchMap(() =>
          this.templatesService
            .list({ page: this.page(), search: this.search.value.trim() })
            .pipe(catchError(() => of(null)))
        ),
        takeUntilDestroyed(this.destroyRef)
      )
      .subscribe((response) => {
        this.loading.set(false);
        if (!response) {
          this.error.set('Impossible de charger les modèles. Vérifiez votre connexion puis réessayez.');
          return;
        }
        this.templates.set(response.results);
        this.count.set(response.count);
      });

    this.search.valueChanges
      .pipe(debounceTime(300), distinctUntilChanged(), takeUntilDestroyed(this.destroyRef))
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

  /** "{{ name }}" for display. */
  token(name: string): string {
    return `{{ ${name} }}`;
  }

  openCreate(): void {
    this.editing.set(null);
    this.formOpen.set(true);
    this.notice.set(null);
  }

  openEdit(template: DocumentTemplate): void {
    this.editing.set(template);
    this.formOpen.set(true);
    this.notice.set(null);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  closeForm(): void {
    this.formOpen.set(false);
    this.editing.set(null);
  }

  onSaved(template: DocumentTemplate): void {
    const created = this.editing() === null;
    this.closeForm();
    this.notice.set(`Modèle « ${template.name} » ${created ? 'créé' : 'mis à jour'}.`);
    // The confirmation is shown at the top of the page.
    window.scrollTo({ top: 0, behavior: 'smooth' });
    this.reload();
  }

  remove(template: DocumentTemplate): void {
    const confirmed = window.confirm(
      `Supprimer le modèle « ${template.name} » ?\n\n` +
        'Les documents déjà générés restent disponibles dans l\'historique.'
    );
    if (!confirmed) {
      return;
    }
    this.templatesService.delete(template.id).subscribe({
      next: () => {
        if (this.editing()?.id === template.id) {
          this.closeForm();
        }
        this.notice.set(`Modèle « ${template.name} » supprimé.`);
        // Stay on a valid page when the last item of the page is deleted.
        if (this.templates().length === 1 && this.page() > 1) {
          this.page.update((page) => page - 1);
        }
        this.reload();
      },
      error: () => this.error.set('La suppression a échoué. Réessayez dans un instant.'),
    });
  }

  generate(template: DocumentTemplate): void {
    this.router.navigate(['/documents'], { queryParams: { template: template.id } });
  }
}