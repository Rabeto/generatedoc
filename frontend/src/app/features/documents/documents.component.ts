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
@Component({
  selector: 'app-documents',
  standalone: true,
  template: `
    <div class="card">
      <p class="step">Étape 2/2 — Documents</p>
      <h2>Génération de documents</h2>
      <p>
        Choisissez un modèle créé à l'étape précédente : un formulaire est
        généré automatiquement avec un champ par variable détectée.
        Remplissez-le puis cliquez sur « Générer » pour obtenir un PDF
        téléchargeable. Vous retrouverez ensuite ce document dans
        l'historique ci-dessous.
      </p>
      <p class="todo-note">
        TODO — à vous de jouer : formulaire dynamique de génération basé
        sur les variables du template, + historique des documents
        générés avec téléchargement.
      </p>
    </div>
  `,
})
export class DocumentsComponent {}
