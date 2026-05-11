// apps/api/src/secretary/dto/create-patient.dto.ts
import {
  IsEmail, IsNotEmpty, IsOptional, IsString, MinLength,
} from 'class-validator';

export class CreatePatientDto {
  // ── Compte ────────────────────────────────────────────────────────────────
  @IsNotEmpty({ message: 'Le nom est requis' })
  @IsString()
  name: string;

  @IsEmail({}, { message: 'Email invalide' })
  email: string;

  @IsString()
  @MinLength(6, { message: 'Mot de passe minimum 6 caractères' })
  password: string;

  @IsOptional() @IsString()
  phone?: string;

  // ── Profil médical ─────────────────────────────────────────────────────────
  @IsOptional() @IsString()
  dateOfBirth?: string;          // ISO string ex: "1992-03-15"

  @IsOptional() @IsString()
  gender?: string;               // "Masculin" | "Féminin" | "Autre"

  @IsOptional() @IsString()
  address?: string;

  @IsOptional() @IsString()
  bloodType?: string;            // "A+" | "B-" | ...

  @IsOptional() @IsString()
  allergies?: string;            // "Pénicilline, Aspirine"

  @IsOptional() @IsString()
  chronicDiseases?: string;      // "Diabète type 2"

  @IsOptional() @IsString()
  notes?: string;
}

