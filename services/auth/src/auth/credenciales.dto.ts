import { Transform } from 'class-transformer';
import { IsByteLength, IsEmail, IsString, Length, MaxLength } from 'class-validator';
import { normalizarEmail } from '../usuarios/usuario';

/** bcrypt solo usa los primeros 72 bytes; una contraseña más larga se rechaza en lugar de truncarse. */
const MAXIMO_BYTES_BCRYPT = 72;

export class CredencialesDto {
  @Transform(({ value }) => (typeof value === 'string' ? normalizarEmail(value) : value))
  @IsEmail()
  @MaxLength(254)
  email!: string;

  @IsString()
  @Length(8, 72)
  @IsByteLength(1, MAXIMO_BYTES_BCRYPT)
  password!: string;
}
