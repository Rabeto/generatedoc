export interface User {
  id: number;
  username: string;
  email: string;
  organization: number | null;
  organization_name: string | null;
}

export interface AuthResponse {
  access: string;
  refresh: string;
  user: User;
}
