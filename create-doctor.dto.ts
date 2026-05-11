// ─────────────────────────────────────────────────────────────────────────────
// apps/api/src/secretary/dto/create-doctor.dto.ts  (dans le même fichier)
// ─────────────────────────────────────────────────────────────────────────────
import {
  IsEmail, IsNotEmpty, IsOptional, IsString, MinLength,
} from 'class-validator';

export class CreateDoctorDto {
  @IsNotEmpty() @IsString()
  name: string;
 
  @IsEmail({}, { message: 'Email invalide' })
  email: string;
 
  @IsString()
  @MinLength(6)
  password: string;
 
  @IsOptional() @IsString()
  phone?: string;
 
  @IsOptional() @IsString()
  specialty?: string;
}