export const ROLES = ['admin', 'cliente'] as const;
export type Rol = (typeof ROLES)[number];

export interface UsuarioPublico {
  id: number;
  email: string;
  rol: Rol;
}

export interface Usuario extends UsuarioPublico {
  hashPassword: string;
}

export function aPublico({ id, email, rol }: UsuarioPublico): UsuarioPublico {
  return { id, email, rol };
}

export function normalizarEmail(email: string): string {
  return email.trim().toLowerCase();
}
