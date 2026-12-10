import { JwtService } from '@nestjs/jwt';
import { DURACION_TOKEN_SEGUNDOS, TokensServicio } from '../../src/auth/tokens.servicio';
import { firmarToken, SECRETO_DE_PRUEBA } from '../utilidades';

describe('TokensServicio.emitir', () => {
  const jwt = new JwtService({
    secret: SECRETO_DE_PRUEBA,
    signOptions: { algorithm: 'HS256', expiresIn: DURACION_TOKEN_SEGUNDOS },
  });
  const emitido = new TokensServicio(jwt).emitir({
    id: 7,
    email: 'ana@correo.com',
    rol: 'cliente',
  });

  it('responde con el formato del contrato', () => {
    expect(emitido).toEqual({
      access_token: expect.any(String),
      token_type: 'Bearer',
      expires_in: 900,
    });
  });

  it('firma con HS256 y los claims sub (texto), email, rol y exp a 15 minutos', () => {
    const { header, payload } = jwt.decode(emitido.access_token, { complete: true });
    expect(header.alg).toBe('HS256');
    expect(payload).toMatchObject({ sub: '7', email: 'ana@correo.com', rol: 'cliente' });
    expect(payload.exp - payload.iat).toBe(900);
  });

  it('se verifica con el secreto de JWT_SECRET', () => {
    expect(jwt.verify(emitido.access_token, { algorithms: ['HS256'] }).sub).toBe('7');
  });
});

describe('TokensServicio.verificar', () => {
  const servicio = new TokensServicio(new JwtService({ secret: SECRETO_DE_PRUEBA }));
  const claims = { sub: '7', email: 'ana@correo.com', rol: 'admin' };

  it('devuelve el usuario con el id como número', () => {
    expect(servicio.verificar(firmarToken(claims))).toEqual({
      id: 7,
      email: 'ana@correo.com',
      rol: 'admin',
    });
  });

  it.each([
    ['un id mayor que el entero seguro', { ...claims, sub: '9007199254740993' }],
    ['un id con ceros a la izquierda', { ...claims, sub: '07' }],
    ['un email que no es texto', { ...claims, email: 1 }],
  ])('devuelve undefined con %s', (_caso, invalidos) => {
    expect(servicio.verificar(firmarToken(invalidos))).toBeUndefined();
  });
});
