from django.db import models


class Patient(models.Model):
    iin = models.CharField('ИИН', max_length=12, unique=True)
    first_name = models.CharField('Имя', max_length=100)
    last_name = models.CharField('Фамилия', max_length=100)
    phone = models.CharField('Телефон', max_length=20)
    birth_date = models.DateField('Дата рождения')
    address = models.CharField('Адрес', max_length=255, blank=True, default='')

    class Meta:
        verbose_name = 'Пациент'
        verbose_name_plural = 'Пациенты'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.last_name} {self.first_name} ({self.iin})'

    @property
    def full_name(self):
        return f'{self.last_name} {self.first_name}'


class Doctor(models.Model):
    first_name = models.CharField('Имя', max_length=100)
    last_name = models.CharField('Фамилия', max_length=100)
    specialization = models.CharField('Специализация', max_length=150)
    cabinet = models.CharField('Кабинет', max_length=20)

    class Meta:
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'
        ordering = ['specialization', 'last_name']

    def __str__(self):
        return f'{self.last_name} {self.first_name} — {self.specialization}'

    @property
    def full_name(self):
        return f'{self.last_name} {self.first_name}'


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('completed', 'Завершён'),
        ('cancelled', 'Отменён'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments', verbose_name='Пациент')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments', verbose_name='Врач')
    date = models.DateField('Дата приёма')
    time = models.TimeField('Время приёма')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField('Примечания', blank=True, default='')
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Приём'
        verbose_name_plural = 'Приёмы'
        ordering = ['-date', '-time']

    def __str__(self):
        return f'{self.patient.full_name} → {self.doctor.full_name} ({self.date})'
