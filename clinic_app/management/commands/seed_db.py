import json
import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from clinic_app.models import Patient, Doctor, Appointment


class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными из seed_data.json'

    def handle(self, *args, **options):
        json_path = os.path.join(os.path.dirname(__file__), 'seed_data.json')

        with open(json_path, encoding='utf-8') as f:
            data = json.load(f)

        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@emhana.kz', 'admin123')
            self.stdout.write(self.style.SUCCESS('Создан суперпользователь: admin / admin123'))

        Patient.objects.all().delete()
        Doctor.objects.all().delete()
        Appointment.objects.all().delete()

        patients_map = {}
        for p in data['patients']:
            obj = Patient.objects.create(
                iin=p['iin'],
                first_name=p['first_name'],
                last_name=p['last_name'],
                phone=p['phone'],
                birth_date=p['birth_date'],
                address=p['address'],
            )
            patients_map[p['iin']] = obj

        self.stdout.write(self.style.SUCCESS(f'Создано пациентов: {len(patients_map)}'))

        doctors_list = []
        for d in data['doctors']:
            obj = Doctor.objects.create(
                first_name=d['first_name'],
                last_name=d['last_name'],
                specialization=d['specialization'],
                cabinet=d['cabinet'],
            )
            doctors_list.append(obj)

        self.stdout.write(self.style.SUCCESS(f'Создано врачей: {len(doctors_list)}'))

        count = 0
        for a in data['appointments']:
            patient = patients_map.get(a['patient_iin'])
            doctor_idx = a['doctor_index']
            if not patient or doctor_idx >= len(doctors_list):
                continue
            doctor = doctors_list[doctor_idx]
            Appointment.objects.create(
                patient=patient,
                doctor=doctor,
                date=a['date'],
                time=a['time'],
                status=a['status'],
                notes=a.get('notes', ''),
            )
            count += 1

        self.stdout.write(self.style.SUCCESS(f'Создано приёмов: {count}'))
        self.stdout.write(self.style.SUCCESS('База данных успешно заполнена!'))
