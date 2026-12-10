import { JwtService } from '@nestjs/jwt';
import { DURACION_TOKEN_SEGUNDOS, TokensServicio } from '../../src/auth/tokens.servicio';
import { SECRETO_DE_PRUEBA } from '../utilidades';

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
