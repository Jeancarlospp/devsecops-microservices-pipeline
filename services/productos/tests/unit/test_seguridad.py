import time
import warnings

import jwt
import pytest
from jwt.warnings import InsecureKeyLengthWarning

from app.seguridad import Usuario, verificar_token
from tests.conftest import SECRETO_DE_PRUEBA, claims_de, firmar_token


def _sin(claim: str) -> dict:
    claims = claims_de()
    del claims[claim]
    return claims


def _token_alg_none() -> str:
    return jwt.encode(claims_de(), None, algorithm="none")


def _token_hs512() -> str:
    # PyJWT avisa que la clave es corta para HS512; aquí solo importa que el algoritmo se rechace.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", InsecureKeyLengthWarning)
        return firmar_token(algoritmo="HS512")


def test_token_valido_devuelve_el_usuario_con_id_numerico():
    usuario = verificar_token(firmar_token(claims_de("admin", "7")), SECRETO_DE_PRUEBA)
    assert usuario == Usuario(id=7, email="ana@correo.com", rol="admin")


@pytest.mark.parametrize(
    "token",
    [
        pytest.param("no-es-un-jwt", id="mal formado"),
        pytest.param(firmar_token(secreto="otro-secreto-de-mas-de-32-caracteres!!"), id="otro secreto"),
        pytest.param(firmar_token(claims_de(exp=int(time.time()) - 1)), id="expirado"),
        pytest.param(_token_alg_none(), id="alg none"),
        pytest.param(_token_hs512(), id="HS512"),
        pytest.param(firmar_token(_sin("exp")), id="sin exp"),
        pytest.param(firmar_token(_sin("sub")), id="sin sub"),
        pytest.param(firmar_token(_sin("email")), id="sin email"),
        pytest.param(firmar_token(_sin("rol")), id="sin rol"),
        pytest.param(firmar_token(claims_de(rol="root")), id="rol desconocido"),
        pytest.param(firmar_token(claims_de(sub="ana")), id="sub no entero"),
        pytest.param(firmar_token(claims_de(sub="0")), id="sub cero"),
        pytest.param(firmar_token(claims_de(sub="07")), id="sub con cero a la izquierda"),
        pytest.param(firmar_token(claims_de(sub="1\n")), id="sub con salto de línea"),
        pytest.param(firmar_token(claims_de(sub=str(2**53))), id="sub mayor que el entero seguro"),
        pytest.param(firmar_token(claims_de(email=1)), id="email no es texto"),
        pytest.param(firmar_token(claims_de(exp="9999999999")), id="exp como texto"),
        pytest.param(firmar_token(claims_de(sub="1٣")), id="sub con dígitos no ASCII"),
    ],
)
def test_token_invalido_devuelve_none(token):
    assert verificar_token(token, SECRETO_DE_PRUEBA) is None
