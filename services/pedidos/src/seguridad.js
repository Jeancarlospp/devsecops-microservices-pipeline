const jwt = require('jsonwebtoken');
const { ErrorHttp } = require('./error-http');
const { idDesdeTexto } = require('./identificadores');

const ALGORITMO = 'HS256';
const ROLES = ['cliente', 'admin'];

function verificar(credencial, secreto) {
  let claims;
  try {
    claims = jwt.verify(credencial, secreto, { algorithms: [ALGORITMO] });
  } catch {
    throw new ErrorHttp(401, 'Token inválido o expirado');
  }

  const id = idDesdeTexto(claims?.sub);
  if (
    !id ||
    typeof claims.email !== 'string' ||
    !ROLES.includes(claims.rol) ||
    !Number.isFinite(claims.exp)
  ) {
    throw new ErrorHttp(401, 'Token inválido o expirado');
  }
  return { id, rol: claims.rol };
}

function autenticar(secreto) {
  return (req, res, next) => {
    const partes = (req.get('authorization') ?? '').split(/[ \t]+/);
    const [esquema, credencial] = partes;
    if (partes.length !== 2 || esquema.toLowerCase() !== 'bearer' || !credencial) {
      throw new ErrorHttp(401, 'Se requiere un token Bearer');
    }
    res.locals.autenticacion = { usuario: verificar(credencial, secreto), credencial };
    next();
  };
}

function exigirCliente(req, res, next) {
  if (res.locals.autenticacion.usuario.rol !== 'cliente') {
    throw new ErrorHttp(403, 'Solo un cliente puede crear pedidos');
  }
  next();
}

module.exports = { autenticar, exigirCliente };
