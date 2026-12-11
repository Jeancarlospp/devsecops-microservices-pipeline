const jwt = require('jsonwebtoken');
const { ErrorHttp } = require('./error-http');
const { idDesdeTexto } = require('./identificadores');

const ALGORITMO = 'HS256';
const ROLES = ['cliente', 'admin'];
const CABECERA_BEARER = /^Bearer[ \t]+(\S+)$/i;

function verificar(token, secreto) {
  let claims;
  try {
    claims = jwt.verify(token, secreto, { algorithms: [ALGORITMO] });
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
    const coincidencia = CABECERA_BEARER.exec(req.get('authorization') ?? '');
    if (!coincidencia) {
      throw new ErrorHttp(401, 'Se requiere un token Bearer');
    }
    const [, token] = coincidencia;
    req.usuario = verificar(token, secreto);
    req.token = token;
    next();
  };
}

function exigirCliente(req, res, next) {
  if (req.usuario.rol !== 'cliente') {
    throw new ErrorHttp(403, 'Solo un cliente puede crear pedidos');
  }
  next();
}

module.exports = { autenticar, exigirCliente };
