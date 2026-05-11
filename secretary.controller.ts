// apps/api/src/secretary/secretary.controller.ts
import {
  Body, Controller, Get, Post, UseGuards,
} from '@nestjs/common';
import { SecretaryService } from './secretary.service';
import { CreatePatientDto } from './dto/create-patient.dto';
import { JwtAuthGuard } from '../auth/jwt-auth.guard';
import { RolesGuard } from '../auth/roles.guard';
import { Roles }      from '../auth/roles.decorator';
import { CurrentUser } from '../auth/auth.decorator';
import { CreateDoctorDto } from './dto/create-doctor.dto';


@Controller('api/secretary')
@UseGuards(JwtAuthGuard, RolesGuard)
@Roles('SECRETARY', 'ADMIN')
export class SecretaryController {
  constructor(private readonly svc: SecretaryService) {}

  // ── Patients ─────────────────────────────────────────────────────────────

  /** GET /api/secretary/patients */
  @Get('patients')
  listPatients() {
    return this.svc.listPatients();
  }

  /** POST /api/secretary/patients */
  @Post('patients')
  createPatient(
    @Body() dto: CreatePatientDto,
    @CurrentUser() user: { id: string },
  ) {
    return this.svc.createPatient(dto, user.id);
  }

  // ── Doctors ──────────────────────────────────────────────────────────────

  /** GET /api/secretary/doctors */
  @Get('doctors')
  listDoctors() {
    return this.svc.listDoctors();
  }

  /** POST /api/secretary/doctors */
  @Post('doctors')
  createDoctor(
    @Body() dto: CreateDoctorDto,
    @CurrentUser() user: { id: string },
  ) {
    return this.svc.createDoctor(dto, user.id);
  }
}