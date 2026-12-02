/**
 * Same rule as the backend (apps/documents/services.py): "{{ name }}" with
 * optional spaces, name made of letters, digits or underscores.
 * Used for live feedback while typing; the server stays the source of truth.
 */
export const VARIABLE_PATTERN = /\{\{\s*(\w+)\s*\}\}/g;

/** Variable names in order of first appearance, without duplicates. */
export function extractVariables(content: string | null | undefined): string[] {
  if (!content) {
    return [];
  }
  const names = Array.from(content.matchAll(VARIABLE_PATTERN), (match) => match[1]);
  return [...new Set(names)];
}

/** "nom_client" -> "Nom client", for form labels. */
export function humanizeVariable(name: string): string {
  const spaced = name.replace(/_+/g, ' ').trim();
  return spaced.charAt(0).toUpperCase() + spaced.slice(1);
}
