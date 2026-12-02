/** Shapes of the /api/documents/ endpoints, mirroring the DRF serializers. */

/** DRF PageNumberPagination envelope used by every list endpoint. */
export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface DocumentTemplate {
  id: number;
  name: string;
  category: string;
  content: string;
  /** Detected server-side, in order of appearance, without duplicates. */
  variables: string[];
  owner: number | null;
  owner_username: string | null;
  organization: number;
  created_at: string;
  updated_at: string;
}

/** Fields a client may send; organization and owner are set by the server. */
export interface DocumentTemplatePayload {
  name: string;
  category?: string;
  content: string;
}

export interface TemplateListParams {
  page?: number;
  search?: string;
  category?: string;
  ordering?: string;
}

/** One value per template variable. */
export type VariableValues = Record<string, string>;

export interface GeneratedDocument {
  id: number;
  /** Null when the source template has been deleted. */
  template: number | null;
  template_name: string;
  content: string;
  values: VariableValues;
  generated_by: number | null;
  generated_by_username: string | null;
  created_at: string;
  download_url: string;
}

export interface GeneratedDocumentListParams {
  page?: number;
  template?: number;
  /** Inclusive, YYYY-MM-DD. */
  created_after?: string;
  /** Inclusive, YYYY-MM-DD. */
  created_before?: string;
  search?: string;
  ordering?: string;
}

/** 400 body returned by the generate endpoint when variables are missing. */
export interface GenerationErrorBody {
  values?: { missing?: string[]; detail?: string } | string[];
}

export interface DownloadedFile {
  blob: Blob;
  filename: string;
}
