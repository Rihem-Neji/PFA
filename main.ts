// apps/api/src/main.ts
import { NestFactory } from '@nestjs/core';
import { ValidationPipe } from '@nestjs/common';
import { AppModule } from './app.module';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  // ── CORS — autorise Next.js (port 3000) ────────────────────────────────────
  app.enableCors({
    origin:      ['http://localhost:3000', 'http://127.0.0.1:3000'],
    credentials: true,
    methods:     ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'],
  });

  // ── Validation globale des DTOs ────────────────────────────────────────────
  app.useGlobalPipes(
    new ValidationPipe({
      whitelist:        true,
      forbidNonWhitelisted: false,
      transform:        true,
    }),
  );

  const port = process.env.PORT ?? 3001;
  await app.listen(port);
  console.log(`\n🚀 NestJS API démarrée sur http://localhost:${port}`);
  console.log(`   Endpoints disponibles :`);
  console.log(`   POST /api/auth/login`);
  console.log(`   GET  /api/auth/me`);
  console.log(`   GET  /api/secretary/patients`);
  console.log(`   POST /api/secretary/patients`);
  console.log(`   GET  /api/secretary/doctors`);
  console.log(`   POST /api/secretary/doctors`);
  console.log(`   GET  /api/patients/:id/profile`);
  console.log(`   PATCH /api/patients/:id/profile`);
  console.log(`   GET  /api/questionnaires?userId=xxx`);
  console.log(`   POST /api/questionnaires\n`);
}
bootstrap();