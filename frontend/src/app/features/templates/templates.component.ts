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
@Component({
  selector: 'app-templates',
  standalone: true,
  template: `
    <div class="card">
      <p class="step">Étape 1/2 — Modèles</p>
      <h2>Modèles de documents</h2>
      <p>
        Créez ici un modèle de document en rédigeant un texte libre contenant
        des variables au format <code>{{ '{{' }} comme_ceci {{ '}}' }}</code>
        (ex : <code>{{ '{{' }} nom_client {{ '}}' }}</code>). Une fois le
        modèle enregistré, vous pourrez passer à l'étape suivante
        (« Documents générés ») pour le remplir et générer un PDF.
      </p>
      <p class="todo-note">
        TODO — à vous de jouer : listez ici les modèles de l'organisation,
        avec un formulaire de création/édition et la détection automatique
        des variables.
      </p>
    </div>
  `,
})
export class TemplatesComponent {}
