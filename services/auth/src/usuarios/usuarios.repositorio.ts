import { Inject, Injectable, OnModuleDestroy } from '@nestjs/common';
import Database from 'better-sqlite3';
import { CONFIGURACION, Configuracion } from '../configuracion';
import { Rol, Usuario } from './usuario';

const ESQUEMA = `
  CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    hash_password TEXT NOT NULL,
    rol TEXT NOT NULL CHECK (rol IN ('admin', 'cliente'))
  )`;
const COLUMNAS = 'id, email, hash_password AS hashPassword, rol';

@Injectable()
export class UsuariosRepositorio implements OnModuleDestroy {
  private readonly db: Database.Database;

  constructor(@Inject(CONFIGURACION) configuracion: Configuracion) {
    this.db = new Database(configuracion.rutaBaseDatos);
    this.db.pragma('journal_mode = WAL');
    this.db.exec(ESQUEMA);
  }

  /** Inserta el usuario; devuelve undefined si el correo ya existe (sin carrera entre consulta e inserción). */
  crear(email: string, hashPassword: string, rol: Rol): Usuario | undefined {
    return this.db
      .prepare<[string, string, Rol], Usuario>(
        `INSERT INTO usuarios (email, hash_password, rol) VALUES (?, ?, ?)
         ON CONFLICT (email) DO NOTHING RETURNING ${COLUMNAS}`,
      )
      .get(email, hashPassword, rol);
  }

  buscarPorEmail(email: string): Usuario | undefined {
    return this.db
      .prepare<[string], Usuario>(`SELECT ${COLUMNAS} FROM usuarios WHERE email = ?`)
      .get(email);
  }

  onModuleDestroy(): void {
    this.db.close();
  }
}
