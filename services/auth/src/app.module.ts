import { DynamicModule, Module } from '@nestjs/common';
import { AuthModule } from './auth/auth.module';
import { CONFIGURACION, Configuracion } from './configuracion';
import { SaludControlador } from './salud.controlador';

@Module({})
export class AppModule {
  static con(configuracion: Configuracion): DynamicModule {
    return {
      module: AppModule,
      global: true,
      imports: [AuthModule],
      controllers: [SaludControlador],
      providers: [{ provide: CONFIGURACION, useValue: configuracion }],
      exports: [CONFIGURACION],
    };
  }
}
