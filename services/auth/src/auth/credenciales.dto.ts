import { Transform } from 'class-transformer';
import { IsByteLength, IsEmail, IsString, MaxLength, MinLength } from 'class-validator';
import { MAXIMO_BYTES_BCRYPT, normalizarEmail } from '../usuarios/usuario';

const EmailNormalizado = () =>
  Transform(({ value }) => (typeof value === 'string' ? normalizarEmail(value) : value));

/** Login: solo forma y límite de bcrypt; un correo o una contraseña que no coinciden dan 401, no 400. */
export class LoginDto {
  @EmailNormalizado()
  @IsString()
  @MaxLength(254)
  email!: string;

  @IsString()
  @IsByteLength(1, MAXIMO_BYTES_BCRYPT)
  password!: string;
}

/** Registro: exige un correo válido y una contraseña de al menos 8 caracteres. */
export class RegistroDto {
  @EmailNormalizado()
  @IsEmail()
  @MaxLength(254)
  email!: string;

  @IsString()
  @MinLength(8)
  @IsByteLength(1, MAXIMO_BYTES_BCRYPT)
  password!: string;
}
