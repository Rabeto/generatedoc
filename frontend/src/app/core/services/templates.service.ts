import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { EMPTY, Observable, expand, reduce } from 'rxjs';

import { environment } from '../../../environments/environment';
import {
  DocumentTemplate,
  DocumentTemplatePayload,
  GeneratedDocument,
  Paginated,
  TemplateListParams,
  VariableValues,
} from '../models/document.model';
import { toHttpParams } from '../utils/http-params';

@Injectable({ providedIn: 'root' })
export class TemplatesService {
  private readonly baseUrl = `${environment.apiUrl}/documents/templates`;

  constructor(private http: HttpClient) {}

  list(params: TemplateListParams = {}): Observable<Paginated<DocumentTemplate>> {
    return this.http.get<Paginated<DocumentTemplate>>(`${this.baseUrl}/`, {
      params: toHttpParams(params),
    });
  }

  /** Every template of the organization (follows pagination), sorted by name. */
  listAll(): Observable<DocumentTemplate[]> {
    return this.list({ page: 1, ordering: 'name' }).pipe(
      // index = number of pages already fetched, so the next page is index + 2.
      expand((page, index) => (page.next ? this.list({ page: index + 2, ordering: 'name' }) : EMPTY)),
      reduce((all, page) => all.concat(page.results), [] as DocumentTemplate[])
    );
  }

  get(id: number): Observable<DocumentTemplate> {
    return this.http.get<DocumentTemplate>(`${this.baseUrl}/${id}/`);
  }

  create(payload: DocumentTemplatePayload): Observable<DocumentTemplate> {
    return this.http.post<DocumentTemplate>(`${this.baseUrl}/`, payload);
  }

  update(id: number, payload: DocumentTemplatePayload): Observable<DocumentTemplate> {
    return this.http.put<DocumentTemplate>(`${this.baseUrl}/${id}/`, payload);
  }

  delete(id: number): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/${id}/`);
  }

  /** Fill the template and create a PDF; a 400 lists the missing variables. */
  generate(id: number, values: VariableValues): Observable<GeneratedDocument> {
    return this.http.post<GeneratedDocument>(`${this.baseUrl}/${id}/generate/`, { values });
  }
}
