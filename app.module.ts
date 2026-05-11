// apps/api/src/app.module.ts
import { Module } from '@nestjs/common';
import { ConfigModule } from '@nestjs/config';
import { PrismaModule }          from './prisma/prisma.module';
import { AuthModule }            from './auth/auth.module';
import { SecretaryModule }       from './secretary/secretary.module';
import { PatientsModule }        from './patients/patients.module';
import { QuestionnairesModule }  from './questionnaires/questionnaires.module';
import { AiModule }              from './ai/ai.module';
import { ReportsModule }         from './reports/reports.module';
import { NotificationsModule }   from './notifications/notifications.module';

@Module({
  imports: [
    ConfigModule.forRoot({ isGlobal: true }),
    PrismaModule,
    AuthModule,
    SecretaryModule,
    PatientsModule,
    QuestionnairesModule,
    AiModule,
    ReportsModule,
    NotificationsModule,
  ],
})
export class AppModule {}