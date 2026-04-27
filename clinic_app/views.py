from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.core.paginator import Paginator
import json

from .models import Patient, Doctor, Appointment
from .forms import AppointmentForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login_page')


@login_required
def dashboard(request):
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    pending = Appointment.objects.filter(status='pending').count()
    completed = Appointment.objects.filter(status='completed').count()
    cancelled = Appointment.objects.filter(status='cancelled').count()

    monthly_data = (
        Appointment.objects
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )
    chart_labels = [item['month'].strftime('%b %Y') for item in monthly_data if item['month']]
    chart_data = [item['count'] for item in monthly_data if item['month']]

    top_doctors = (
        Doctor.objects
        .annotate(count=Count('appointments'))
        .order_by('-count')[:5]
    )

    recent_appointments = Appointment.objects.select_related('patient', 'doctor').order_by('-created_at')[:10]

    context = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'pending': pending,
        'completed': completed,
        'cancelled': cancelled,
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
        'doughnut_data': json.dumps([pending, completed, cancelled]),
        'top_doctors': top_doctors,
        'recent_appointments': recent_appointments,
    }
    return render(request, 'dashboard.html', context)


@login_required
def appointments_list(request):
    qs = Appointment.objects.select_related('patient', 'doctor').order_by('-date', '-time')

    status_filter = request.GET.get('status', '')
    search_iin = request.GET.get('iin', '').strip()

    if status_filter:
        qs = qs.filter(status=status_filter)
    if search_iin:
        qs = qs.filter(patient__iin__icontains=search_iin)

    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'search_iin': search_iin,
    }
    return render(request, 'appointments.html', context)


@login_required
def appointment_create(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Приём успешно создан.')
            return redirect('appointments_list')
    else:
        form = AppointmentForm()
    return render(request, 'appointment_form.html', {'form': form, 'title': 'Новый приём'})


@login_required
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Приём обновлён.')
            return redirect('appointments_list')
    else:
        form = AppointmentForm(instance=appointment)
    return render(request, 'appointment_form.html', {'form': form, 'title': 'Редактировать приём'})


@login_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'Приём удалён.')
        return redirect('appointments_list')
    return render(request, 'appointment_confirm_delete.html', {'appointment': appointment})


@login_required
def patients_list(request):
    qs = Patient.objects.all()
    search = request.GET.get('q', '').strip()
    if search:
        qs = qs.filter(iin__icontains=search) | qs.filter(last_name__icontains=search)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'patients.html', {'page_obj': page_obj, 'search': search})


@login_required
def doctors_list(request):
    doctors = Doctor.objects.annotate(count=Count('appointments')).order_by('specialization')
    return render(request, 'doctors.html', {'doctors': doctors})
