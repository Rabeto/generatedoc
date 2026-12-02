import { HttpParams } from '@angular/common/http';

/** Build query params from an object, skipping empty values. */
export function toHttpParams(source: object = {}): HttpParams {
  let params = new HttpParams();
  for (const [key, value] of Object.entries(source)) {
    if (value !== undefined && value !== null && value !== '') {
      params = params.set(key, String(value));
    }
  }
  return params;
}
