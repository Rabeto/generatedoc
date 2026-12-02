import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable, map } from 'rxjs';

import { environment } from '../../../environments/environment';
import {
  DownloadedFile,
  GeneratedDocument,
  GeneratedDocumentListParams,
  Paginated,
} from '../models/document.model';
import { filenameFromContentDisposition } from '../utils/download';
import { toHttpParams } from '../utils/http-params';

@Injectable({ providedIn: 'root' })
export class DocumentsService {
  private readonly baseUrl = `${environment.apiUrl}/documents/generated`;

  constructor(private http: HttpClient) {}

  list(params: GeneratedDocumentListParams = {}): Observable<Paginated<GeneratedDocument>> {
    return this.http.get<Paginated<GeneratedDocument>>(`${this.baseUrl}/`, {
      params: toHttpParams(params),
    });
  }

  /**
   * Fetch the PDF through the authenticated endpoint. A plain link would not
   * work: the JWT travels in a header, which only HttpClient can add.
   */
  download(document: GeneratedDocument): Observable<DownloadedFile> {
    return this.http
      .get(document.download_url, { responseType: 'blob', observe: 'response' })
      .pipe(
        map((response) => ({
          blob: response.body as Blob,
          filename:
            filenameFromContentDisposition(response.headers.get('Content-Disposition')) ??
            `document-${document.id}.pdf`,
        }))
      );
  }
}
