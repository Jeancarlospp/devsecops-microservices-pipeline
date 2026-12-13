import { Controller, Get, INestApplication, UseGuards } from '@nestjs/common';
import { AuthModule } from '../../src/auth/auth.module';
import { GuardaJwt, GuardaRoles, Roles } from '../../src/auth/guardas';
import { configuracionDePrueba, crearApp, firmarToken, obtener } from '../utilidades';

/** auth no tiene endpoints solo para admin: este controlador de prueba ejercita las guardas. */
@Controller('prueba')
@UseGuards(GuardaJwt, GuardaRoles)
class ControladorDePrueba {
  @Get('solo-admin')
  @Roles(['admin'])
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
  const pedir = (ruta: string, autorizacion?: string) => obtener(app, ruta, autorizacion);

  beforeAll(async () => {
    app = await crearApp(configuracionDePrueba(), {
      imports: [AuthModule],
      controllers: [ControladorDePrueba],
    });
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
