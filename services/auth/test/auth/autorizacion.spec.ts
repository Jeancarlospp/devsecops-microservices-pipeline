import { Controller, Get, INestApplication, UseGuards } from '@nestjs/common';
import { Test } from '@nestjs/testing';
import request from 'supertest';
import { AppModule } from '../../src/app.module';
import { AuthModule } from '../../src/auth/auth.module';
import { GuardaJwt, GuardaRoles, Roles } from '../../src/auth/guardas';
import { configurarApp } from '../../src/configurar-app';
import { configuracionDePrueba, firmarToken } from '../utilidades';

/** auth no tiene endpoints solo para admin: este controlador de prueba ejercita las guardas. */
@Controller('prueba')
@UseGuards(GuardaJwt, GuardaRoles)
class ControladorDePrueba {
  @Get('solo-admin')
  @Roles('admin')
  soloAdmin() {
    return { ok: true };
  }

  @Get('cualquier-rol')
  cualquierRol() {
    return { ok: true };
  }
}

describe('Autorización por rol (GuardaRoles)', () => {
  let app: INestApplication;
  const tokenDe = (rol: string) =>
    `Bearer ${firmarToken({ sub: '1', email: 'x@correo.com', rol })}`;
  const pedir = (ruta: string, autorizacion?: string) => {
    const peticion = request(app.getHttpServer()).get(ruta);
    return autorizacion ? peticion.set('Authorization', autorizacion) : peticion;
  };

  beforeAll(async () => {
    const modulo = await Test.createTestingModule({
      imports: [AppModule.con(configuracionDePrueba()), AuthModule],
      controllers: [ControladorDePrueba],
    }).compile();
    app = configurarApp(modulo.createNestApplication({ logger: ['error'] }));
    await app.init();
  });

  afterAll(async () => {
    await app.close();
  });

  it('permite el acceso al rol requerido', async () => {
    await pedir('/prueba/solo-admin', tokenDe('admin')).expect(200);
  });

  it('responde 403 si el rol no tiene permiso', async () => {
    await pedir('/prueba/solo-admin', tokenDe('cliente')).expect(403);
  });

  it('responde 401 (no 403) si no hay token', async () => {
    await pedir('/prueba/solo-admin').expect(401);
  });

  it('sin @Roles basta con estar autenticado', async () => {
    await pedir('/prueba/cualquier-rol', tokenDe('cliente')).expect(200);
    await pedir('/prueba/cualquier-rol').expect(401);
  });
});
