import { Injectable, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { Observable, finalize, map, shareReplay, tap } from 'rxjs';
import { environment } from '../../../environments/environment';
import { AuthResponse, User } from '../models/user.model';

const ACCESS_TOKEN_KEY = 'docgen_access_token';
const REFRESH_TOKEN_KEY = 'docgen_refresh_token';

@Injectable({ providedIn: 'root' })
export class AuthService {
  currentUser = signal<User | null>(null);

  /** Refresh request in progress, shared by all requests that got a 401. */
  private refreshInFlight$: Observable<string> | null = null;

  constructor(private http: HttpClient, private router: Router) {
    const stored = localStorage.getItem('docgen_user');
    if (stored) {
      this.currentUser.set(JSON.parse(stored));
    }
  }

  login(username: string, password: string): Observable<AuthResponse> {
    return this.http
      .post<AuthResponse>(`${environment.apiUrl}/auth/login/`, { username, password })
      .pipe(
        tap((res) => {
          localStorage.setItem(ACCESS_TOKEN_KEY, res.access);
          localStorage.setItem(REFRESH_TOKEN_KEY, res.refresh);
          localStorage.setItem('docgen_user', JSON.stringify(res.user));
          this.currentUser.set(res.user);
        })
      );
  }

  register(payload: {
    username: string;
    email: string;
    password: string;
    organization_name: string;
  }): Observable<User> {
    return this.http.post<User>(`${environment.apiUrl}/auth/register/`, payload);
  }

  logout(): void {
    localStorage.removeItem(ACCESS_TOKEN_KEY);
    localStorage.removeItem(REFRESH_TOKEN_KEY);
    localStorage.removeItem('docgen_user');
    this.currentUser.set(null);
    this.router.navigate(['/login']);
  }

  getAccessToken(): string | null {
    return localStorage.getItem(ACCESS_TOKEN_KEY);
  }

  getRefreshToken(): string | null {
    return localStorage.getItem(REFRESH_TOKEN_KEY);
  }

  /**
   * Exchange the refresh token for a new access token. Concurrent callers
   * share a single request so that several expired calls trigger one refresh.
   */
  refreshAccessToken(): Observable<string> {
    if (!this.refreshInFlight$) {
      this.refreshInFlight$ = this.http
        .post<{ access: string; refresh?: string }>(`${environment.apiUrl}/auth/refresh/`, {
          refresh: this.getRefreshToken(),
        })
        .pipe(
          tap((res) => {
            localStorage.setItem(ACCESS_TOKEN_KEY, res.access);
            // Refresh tokens are rotated by the backend (ROTATE_REFRESH_TOKENS).
            if (res.refresh) {
              localStorage.setItem(REFRESH_TOKEN_KEY, res.refresh);
            }
          }),
          map((res) => res.access),
          finalize(() => (this.refreshInFlight$ = null)),
          shareReplay(1)
        );
    }
    return this.refreshInFlight$;
  }

  isAuthenticated(): boolean {
    return !!this.getAccessToken();
  }
}
