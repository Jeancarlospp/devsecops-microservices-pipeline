import { Transform } from 'class-transformer';
import { IsByteLength, IsEmail, IsString, MaxLength, MinLength } from 'class-validator';
import { MAXIMO_BYTES_BCRYPT, normalizarEmail } from '../usuarios/usuario';

export class CredencialesDto {
  @Transform(({ value }) => (typeof value === 'string' ? normalizarEmail(value) : value))
  @IsEmail()
  @MaxLength(254)
  email!: string;

  @IsString()
  @MinLength(8)
  @IsByteLength(1, MAXIMO_BYTES_BCRYPT)
  password!: string;
}
