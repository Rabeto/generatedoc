import { HttpErrorResponse, HttpInterceptorFn, HttpRequest } from '@angular/common/http';
import { inject } from '@angular/core';
import { catchError, switchMap, throwError } from 'rxjs';
import { environment } from '../../../environments/environment';
import { AuthService } from './auth.service';

// Public endpoints: no token is sent, and a 401 means "bad credentials",
// not "expired session". Sending a stale token would make Django reject
// even these public calls with a 401.
const AUTH_ENDPOINTS = ['/auth/login/', '/auth/register/', '/auth/refresh/'];

// Absolute API base URL (environment.apiUrl may be relative in production).
const API_URL = new URL(environment.apiUrl, window.location.origin).href;

function isApiRequest(url: string): boolean {
  return new URL(url, window.location.origin).href.startsWith(API_URL);
}

function isAuthEndpoint(url: string): boolean {
  return AUTH_ENDPOINTS.some((endpoint) => url.includes(endpoint));
}

function withToken(req: HttpRequest<unknown>, token: string | null): HttpRequest<unknown> {
  return token ? req.clone({ setHeaders: { Authorization: `Bearer ${token}` } }) : req;
}

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  // Never leak the JWT to third-party URLs, and keep public endpoints public.
  if (!isApiRequest(req.url) || isAuthEndpoint(req.url)) {
    return next(req);
  }

  const auth = inject(AuthService);

  return next(withToken(req, auth.getAccessToken())).pipe(
    catchError((error: unknown) => {
      if (!(error instanceof HttpErrorResponse) || error.status !== 401) {
        return throwError(() => error);
      }
      if (!auth.getRefreshToken()) {
        auth.logout();
        return throwError(() => error);
      }
      // Access token expired: refresh it once, then replay the request.
      return auth.refreshAccessToken().pipe(
        switchMap((token) => next(withToken(req, token))),
        catchError((refreshError: unknown) => {
          // Refresh token expired or revoked: back to the login page.
          auth.logout();
          return throwError(() => refreshError);
        })
      );
    })
  );
};
