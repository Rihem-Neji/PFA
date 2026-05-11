// prisma/seed.ts
// Exécuter avec : npx ts-node prisma/seed.ts
// OU avec tsx    : npx tsx prisma/seed.ts

import { PrismaClient } from '@prisma/client';
import bcrypt from 'bcryptjs';

const prisma = new PrismaClient();

async function main() {
  console.log('🌱 Seed en cours...\n');

  // ── 1. Secrétaire ─────────────────────────────────────────────────────────
  const secretaryEmail = 'secretaire@medplatform.dz';
  const secretaryExists = await prisma.user.findUnique({ where: { email: secretaryEmail } });

  if (!secretaryExists) {
    await prisma.user.create({
      data: {
        name:     'Secrétariat Principal',
        email:    secretaryEmail,
        password: await bcrypt.hash('secretary123', 12),
        role:     'SECRETARY',
        phone:    '+213 XX XX XX XX',
      },
    });
    console.log('✅ Secrétaire créé');
    console.log('   Email    :', secretaryEmail);
    console.log('   Password : secretary123\n');
  } else {
    console.log('ℹ️  Secrétaire déjà existant :', secretaryEmail, '\n');
  }

  // ── 2. Médecin de démo ────────────────────────────────────────────────────
  const doctorEmail = 'docteur.demo@medplatform.dz';
  const doctorExists = await prisma.user.findUnique({ where: { email: doctorEmail } });

  if (!doctorExists) {
    await prisma.user.create({
      data: {
        name:     'Dr. Mohammed Benali',
        email:    doctorEmail,
        password: await bcrypt.hash('doctor123', 12),
        role:     'DOCTOR',
        phone:    '+213 XX XX XX XX',
      },
    });
    console.log('✅ Médecin démo créé');
    console.log('   Email    :', doctorEmail);
    console.log('   Password : doctor123\n');
  } else {
    console.log('ℹ️  Médecin démo déjà existant :', doctorEmail, '\n');
  }

  console.log('🎉 Seed terminé !');
}

main()
  .catch((e) => { console.error('❌ Erreur seed :', e); process.exit(1); })
  .finally(async () => { await prisma.$disconnect(); });