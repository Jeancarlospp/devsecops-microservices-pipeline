import { Controller, Get } from '@nestjs/common';

@Controller('health')
export class SaludControlador {
  @Get()
  estado(): { estado: string } {
    return { estado: 'ok' };
  }
}
