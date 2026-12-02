import { Component } from '@angular/core';

/**
 * =====================================================================
 *  TODO CANDIDAT — Écran "Génération & historique des documents"
 * =====================================================================
 *
 * À implémenter :
 *   1. Sélection d'un template existant.
 *   2. Génération DYNAMIQUE d'un formulaire Angular Reactive Forms à
 *      partir des variables détectées dans le template choisi
 *      (ex: FormGroup construit dynamiquement à partir d'un tableau de
 *      noms de variables renvoyé par l'API).
 *   3. Bouton "Générer" qui appelle l'endpoint de génération côté
 *      backend et déclenche le téléchargement du fichier (.docx et/ou
 *      .pdf selon ce qui a été implémenté côté backend).
 *   4. Historique des documents déjà générés (liste avec date, auteur,
 *      template utilisé, lien de téléchargement).
 *
 * C'est l'écran le plus représentatif du métier : soignez
 * particulièrement la gestion des états (chargement, erreur, succès)
 * et l'expérience de génération/téléchargement.
 */

import { ChangeDetectionStrategy, OnInit, computed, signal } from '@angular/core';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';

import { DocumentTemplate, GeneratedDocument } from '../../core/models/document.model';
import { TemplatesService } from '../../core/services/templates.service';
import { DocumentHistoryComponent } from './document-history/document-history.component';
import { GenerateDocumentComponent } from './generate-document/generate-document.component';

@Component({
  selector: 'app-documents',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink, GenerateDocumentComponent, DocumentHistoryComponent],
  templateUrl: './documents.component.html',
  styleUrl: './documents.component.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DocumentsComponent implements OnInit {
  readonly templates = signal<DocumentTemplate[]>([]);
  readonly loadingTemplates = signal(true);
  readonly templatesError = signal<string | null>(null);
  /** Shown when ?template=<id> does not match a template of the organization. */
  readonly notFound = signal(false);

  readonly templateId = new FormControl<number | null>(null);
  private readonly selectedId = signal<number | null>(null);
  readonly selectedTemplate = computed(
    () => this.templates().find((template) => template.id === this.selectedId()) ?? null
  );

  /** Incremented after each generation so the history reloads. */
  readonly historyRefresh = signal(0);

  constructor(
    private templatesService: TemplatesService,
    private route: ActivatedRoute,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.templateId.valueChanges.subscribe((id) => this.select(id));
    this.loadTemplates();
  }

  loadTemplates(): void {
    this.loadingTemplates.set(true);
    this.templatesError.set(null);
    this.templatesService.listAll().subscribe({
      next: (templates) => {
        this.templates.set(templates);
        this.loadingTemplates.set(false);
        this.preselectFromUrl();
      },
      error: () => {
        this.loadingTemplates.set(false);
        this.templatesError.set('Impossible de charger les modèles. Réessayez dans un instant.');
      },
    });
  }

  onGenerated(_document: GeneratedDocument): void {
    this.historyRefresh.update((value) => value + 1);
  }

  /** Coming from "Générer un document" on the Templates screen. */
  private preselectFromUrl(): void {
    const raw = this.route.snapshot.queryParamMap.get('template');
    if (!raw) {
      return;
    }
    const id = Number(raw);
    if (this.templates().some((template) => template.id === id)) {
      this.templateId.setValue(id);
    } else {
      // Deleted template or one of another organization: never shown.
      this.notFound.set(true);
      this.updateUrl(null);
    }
  }

  private select(id: number | null): void {
    this.selectedId.set(id);
    if (id !== null) {
      this.notFound.set(false);
    }
    this.updateUrl(id);
  }

  /** Keep ?template=<id> in sync so the page can be refreshed or shared. */
  private updateUrl(id: number | null): void {
    this.router.navigate([], {
      relativeTo: this.route,
      queryParams: { template: id },
      replaceUrl: true,
    });
  }
}