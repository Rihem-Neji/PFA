// apps/api/src/secretary/secretary.service.ts
import {
  Injectable, ConflictException, NotFoundException,
} from '@nestjs/common';
import * as bcrypt from 'bcryptjs';
import { PrismaService } from '../prisma/prisma.service';
import { CreatePatientDto } from './dto/create-patient.dto';
import { CreateDoctorDto } from './dto/create-doctor.dto';


@Injectable()
export class SecretaryService {
  constructor(private readonly prisma: PrismaService) {}

  // ── PATIENTS ───────────────────────────────────────────────────────────────

  async listPatients() {
    return this.prisma.user.findMany({
      where:   { role: 'PATIENT' },
      select: {
        id: true, name: true, email: true, phone: true,
        isActive: true, createdAt: true,
        patientProfile: {
          select: {
            dateOfBirth: true, gender: true,
            bloodType: true, chronicDiseases: true,
          },
        },
        _count: { select: { questionnaires: true } },
      },
      orderBy: { createdAt: 'desc' },
    });
  }

  async createPatient(dto: CreatePatientDto, creatorId: string) {
    const exists = await this.prisma.user.findUnique({
      where: { email: dto.email.toLowerCase().trim() },
    });
    if (exists) throw new ConflictException('Cet email est déjà utilisé');

    const hashed = await bcrypt.hash(dto.password, 12);

    return this.prisma.user.create({
      data: {
        name:        dto.name.trim(),
        email:       dto.email.toLowerCase().trim(),
        password:    hashed,
        phone:       dto.phone?.trim()  || null,
        role:        'PATIENT',
        createdById: creatorId,
        patientProfile: {
          create: {
            dateOfBirth:     dto.dateOfBirth     ? new Date(dto.dateOfBirth) : null,
            gender:          dto.gender          || null,
            address:         dto.address         || null,
            bloodType:       dto.bloodType       || null,
            allergies:       dto.allergies       || null,
            chronicDiseases: dto.chronicDiseases || null,
            notes:           dto.notes           || null,
          },
        },
      },
      select: {
        id: true, name: true, email: true, phone: true,
        role: true, createdAt: true, patientProfile: true,
      },
    });
  }

  // ── DOCTORS ────────────────────────────────────────────────────────────────

  async listDoctors() {
    return this.prisma.user.findMany({
      where:   { role: 'DOCTOR' },
      select:  { id: true, name: true, email: true, phone: true, isActive: true, createdAt: true },
      orderBy: { name: 'asc' },
    });
  }

  async createDoctor(dto: CreateDoctorDto, creatorId: string) {
    const exists = await this.prisma.user.findUnique({
      where: { email: dto.email.toLowerCase().trim() },
    });
    if (exists) throw new ConflictException('Cet email est déjà utilisé');

    const hashed = await bcrypt.hash(dto.password, 12);

    return this.prisma.user.create({
      data: {
        name:        dto.name.trim(),
        email:       dto.email.toLowerCase().trim(),
        password:    hashed,
        phone:       dto.phone?.trim()    || null,
        role:        'DOCTOR',
        createdById: creatorId,
      },
      select: { id: true, name: true, email: true, phone: true, role: true, createdAt: true },
    });
  }
}