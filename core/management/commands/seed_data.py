from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Doctor, UserProfile, Appointment
import datetime
import random


DOCTORS = [
    {
        "first_name": "Amina", "last_name": "Omondi",
        "specialty": "pediatrics", "hospital": "Aga Khan University Hospital",
        "location": "nairobi", "experience_years": 12, "consultation_fee": 5000,
        "is_verified": True, "accepts_insurance": True, "rating": 4.9, "review_count": 143,
        "avatar_color": "teal",
        "bio": "Dr. Amina Omondi is a board-certified pediatrician with over 12 years of experience caring for children from newborns to adolescents. She specializes in childhood development, immunizations, and managing chronic conditions in children.",
        "phone": "+254 720 111 222",
        "available_saturday": True,
    },
    {
        "first_name": "James", "last_name": "Kariuki",
        "specialty": "cardiology", "hospital": "Nairobi Hospital",
        "location": "nairobi", "experience_years": 18, "consultation_fee": 8000,
        "is_verified": True, "accepts_insurance": True, "rating": 4.8, "review_count": 201,
        "avatar_color": "blue",
        "bio": "Dr. James Kariuki is a consultant cardiologist specializing in pediatric and adult heart disease. He trained at the University of Nairobi and completed fellowship training at Great Ormond Street Hospital in London.",
        "phone": "+254 722 333 444",
    },
    {
        "first_name": "Wanjiru", "last_name": "Muthoni",
        "specialty": "neonatology", "hospital": "Kenyatta National Hospital",
        "location": "nairobi", "experience_years": 9, "consultation_fee": 4500,
        "is_verified": True, "accepts_insurance": True, "rating": 4.7, "review_count": 89,
        "avatar_color": "emerald",
        "bio": "Dr. Wanjiru Muthoni is a neonatologist specializing in the care of premature and critically ill newborns. She heads the NICU at KNH and has pioneered kangaroo mother care programs across Kenya.",
        "phone": "+254 711 555 666",
        "available_saturday": True,
    },
    {
        "first_name": "David", "last_name": "Otieno",
        "specialty": "neurology", "hospital": "MP Shah Hospital",
        "location": "nairobi", "experience_years": 15, "consultation_fee": 7000,
        "is_verified": True, "accepts_insurance": True, "rating": 4.9, "review_count": 112,
        "avatar_color": "violet",
        "bio": "Dr. David Otieno is a consultant neurologist with expertise in pediatric epilepsy, cerebral palsy, and neurodevelopmental disorders. He completed advanced training at the Cleveland Clinic.",
        "phone": "+254 733 777 888",
    },
    {
        "first_name": "Fatuma", "last_name": "Abdi",
        "specialty": "infectious_disease", "hospital": "Coast General Hospital",
        "location": "mombasa", "experience_years": 11, "consultation_fee": 3500,
        "is_verified": True, "accepts_insurance": True, "rating": 4.8, "review_count": 76,
        "avatar_color": "rose",
        "bio": "Dr. Fatuma Abdi is an infectious disease specialist with a focus on pediatric HIV, tuberculosis, and tropical diseases prevalent in coastal Kenya. She is a leading advocate for childhood vaccination programs.",
        "phone": "+254 744 999 000",
        "available_saturday": True,
    },
    {
        "first_name": "Peter", "last_name": "Ngugi",
        "specialty": "developmental_pediatrics", "hospital": "Gertrude Children Hospital",
        "location": "nairobi", "experience_years": 7, "consultation_fee": 4000,
        "is_verified": True, "accepts_insurance": True, "rating": 4.6, "review_count": 58,
        "avatar_color": "indigo",
        "bio": "Dr. Peter Ngugi specializes in developmental pediatrics, autism spectrum disorder, ADHD, and learning disabilities. He works closely with families, schools, and therapists to provide comprehensive child development support.",
        "phone": "+254 755 111 222",
    },
    {
        "first_name": "Grace", "last_name": "Chebet",
        "specialty": "pediatric_surgery", "hospital": "Moi Teaching and Referral Hospital",
        "location": "eldoret", "experience_years": 20, "consultation_fee": 9000,
        "is_verified": True, "accepts_insurance": True, "rating": 4.9, "review_count": 167,
        "avatar_color": "teal",
        "bio": "Dr. Grace Chebet is a senior consultant pediatric surgeon with two decades of experience. She specializes in minimally invasive surgery for children and has trained over 40 surgeons across East Africa.",
        "phone": "+254 766 333 444",
    },
    {
        "first_name": "Hassan", "last_name": "Mohammed",
        "specialty": "hematology", "hospital": "Aga Khan Hospital Mombasa",
        "location": "mombasa", "experience_years": 13, "consultation_fee": 6000,
        "is_verified": False, "accepts_insurance": True, "rating": 4.5, "review_count": 44,
        "avatar_color": "blue",
        "bio": "Dr. Hassan Mohammed is a pediatric hematologist specializing in sickle cell disease, blood cancers, and clotting disorders. He runs a sickle cell disease clinic serving coastal Kenya.",
        "phone": "+254 777 555 666",
    },
    {
        "first_name": "Lucy", "last_name": "Achieng",
        "specialty": "endocrinology", "hospital": "Avenue Hospital Kisumu",
        "location": "kisumu", "experience_years": 8, "consultation_fee": 3800,
        "is_verified": True, "accepts_insurance": False, "rating": 4.4, "review_count": 32,
        "avatar_color": "emerald",
        "bio": "Dr. Lucy Achieng is an endocrinologist managing pediatric diabetes, thyroid conditions, and growth disorders. She is passionate about diabetes education and runs a diabetes camp for children annually.",
        "phone": "+254 788 777 888",
        "available_saturday": True,
    },
    {
        "first_name": "Samuel", "last_name": "Waweru",
        "specialty": "oncology", "hospital": "Kenyatta University Teaching Hospital",
        "location": "nairobi", "experience_years": 16, "consultation_fee": 8500,
        "is_verified": True, "accepts_insurance": True, "rating": 4.8, "review_count": 93,
        "avatar_color": "violet",
        "bio": "Dr. Samuel Waweru is a pediatric oncologist specializing in childhood cancers including leukemia, lymphoma, and solid tumors. He leads the pediatric oncology unit and advocates for expanded cancer care access in Kenya.",
        "phone": "+254 799 999 000",
    },
    {
        "first_name": "Beatrice", "last_name": "Kamau",
        "specialty": "dermatology", "hospital": "Nairobi West Hospital",
        "location": "nairobi", "experience_years": 6, "consultation_fee": 3200,
        "is_verified": False, "accepts_insurance": True, "rating": 4.3, "review_count": 28,
        "avatar_color": "rose",
        "bio": "Dr. Beatrice Kamau is a dermatologist with special interest in pediatric skin conditions including eczema, psoriasis, and birthmarks. She uses modern, minimally invasive treatments tailored for young patients.",
        "phone": "+254 710 123 456",
        "available_saturday": True,
    },
    {
        "first_name": "Edwin", "last_name": "Barasa",
        "specialty": "pulmonology", "hospital": "Eldoret Chest Hospital",
        "location": "eldoret", "experience_years": 10, "consultation_fee": 4200,
        "is_verified": True, "accepts_insurance": True, "rating": 4.6, "review_count": 61,
        "avatar_color": "indigo",
        "bio": "Dr. Edwin Barasa is a pulmonologist specializing in pediatric asthma, bronchitis, and respiratory infections. He heads the pulmonology department at Eldoret Chest Hospital and has published research on childhood asthma management.",
        "phone": "+254 721 234 567",
    },
]


class Command(BaseCommand):
    help = 'Seed the database with sample MEDIFIND doctors and users'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('🌱 Seeding MEDIFIND database...'))

        # Clear existing data
        Doctor.objects.all().delete()
        Appointment.objects.filter(user__username__startswith='demo').delete()

        # Create doctors
        for d in DOCTORS:
            Doctor.objects.create(**d)

        self.stdout.write(f'  ✓ Created {len(DOCTORS)} doctors')

        # Create demo user
        user, created = User.objects.get_or_create(username='demo')
        if created:
            user.set_password('medifind123')
            user.first_name = 'Jane'
            user.last_name = 'Wanjiku'
            user.email = 'jane@example.com'
            user.save()
            UserProfile.objects.create(user=user, phone='+254 712 345 678', county='nairobi', child_name='Emma Wanjiku')
            self.stdout.write('  ✓ Created demo user (username: demo, password: medifind123)')
        else:
            self.stdout.write('  ✓ Demo user already exists')

        # Create sample appointments
        doctors = list(Doctor.objects.all())
        today = datetime.date.today()

        Appointment.objects.create(
            user=user,
            doctor=doctors[0],
            appointment_date=today + datetime.timedelta(days=3),
            appointment_time=datetime.time(10, 0),
            status='confirmed',
            patient_name='Emma Wanjiku',
            patient_age=4,
            notes='Annual checkup and vaccinations',
        )
        Appointment.objects.create(
            user=user,
            doctor=doctors[2],
            appointment_date=today + datetime.timedelta(days=10),
            appointment_time=datetime.time(14, 30),
            status='pending',
            patient_name='Emma Wanjiku',
            patient_age=4,
            notes='Follow-up consultation',
        )
        Appointment.objects.create(
            user=user,
            doctor=doctors[1],
            appointment_date=today - datetime.timedelta(days=14),
            appointment_time=datetime.time(9, 0),
            status='completed',
            patient_name='Emma Wanjiku',
            patient_age=4,
        )

        self.stdout.write('  ✓ Created sample appointments')

        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@medifind.co.ke', 'admin123')
            self.stdout.write('  ✓ Created admin user (username: admin, password: admin123)')

        self.stdout.write(self.style.SUCCESS('\n✅ Seeding complete!'))
        self.stdout.write('')
        self.stdout.write('  🌐 Run: python manage.py runserver')
        self.stdout.write('  👤 Demo login: demo / medifind123')
        self.stdout.write('  🔧 Admin: /admin/ → admin / admin123')
