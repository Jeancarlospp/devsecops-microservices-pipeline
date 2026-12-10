import { Inject, Injectable, OnModuleDestroy } from '@nestjs/common';
import Database from 'better-sqlite3';
import { CONFIGURACION, Configuracion } from '../configuracion';
import { Rol, Usuario } from './usuario';

const ESQUEMA = `
  CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    hash_password TEXT NOT NULL,
    rol TEXT NOT NULL CHECK (rol IN ('admin', 'cliente'))
  )`;

@Injectable()
export class UsuariosRepositorio implements OnModuleDestroy {
  private readonly db: Database.Database;
  private readonly insertar: Database.Statement<[string, string, Rol], Usuario>;
  private readonly seleccionarPorEmail: Database.Statement<[string], Usuario>;

  constructor(@Inject(CONFIGURACION) configuracion: Configuracion) {
    this.db = new Database(configuracion.rutaBaseDatos);
    this.db.pragma('journal_mode = WAL');
    this.db.exec(ESQUEMA);
    this.insertar = this.db.prepare(
      `INSERT INTO usuarios (email, hash_password, rol) VALUES (?, ?, ?)
       ON CONFLICT (email) DO NOTHING
       RETURNING id, email, hash_password AS hashPassword, rol`,
    );
    this.seleccionarPorEmail = this.db.prepare(
      'SELECT id, email, hash_password AS hashPassword, rol FROM usuarios WHERE email = ?',
    );
  }

  /** Inserta el usuario; devuelve undefined si el correo ya existe (sin carrera entre consulta e inserción). */
  crear(email: string, hashPassword: string, rol: Rol): Usuario | undefined {
    return this.insertar.get(email, hashPassword, rol);
  }

  buscarPorEmail(email: string): Usuario | undefined {
    return this.seleccionarPorEmail.get(email);
  }

  onModuleDestroy(): void {
    this.db.close();
  }
}
