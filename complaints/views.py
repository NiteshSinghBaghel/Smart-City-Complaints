from functools import wraps

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CitizenRegistrationForm, ComplaintForm, ComplaintStatusForm
from .models import Complaint


def staff_required(view_func):
    """Restrict a view to authenticated staff/admin users."""

    @login_required
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied('You do not have permission to access this page.')
        return view_func(request, *args, **kwargs)

    return _wrapped_view


def _get_complaint_stats(queryset):
    """Compute total, pending, in-progress, and resolved counts for a queryset."""
    return {
        'total_count': queryset.count(),
        'pending_count': queryset.filter(status='Pending').count(),
        'in_progress_count': queryset.filter(status='In Progress').count(),
        'resolved_count': queryset.filter(status='Resolved').count(),
    }


def home(request):
    """Public landing page introducing the Smart City Complaint System."""
    categories = [
        {
            'name': 'Garbage Collection',
            'icon': 'bi-trash',
            'description': 'Report uncollected waste, overflowing bins, or irregular garbage pickup.',
        },
        {
            'name': 'Water Supply',
            'icon': 'bi-droplet',
            'description': 'Report water leakage, low pressure, contamination, or supply disruption.',
        },
        {
            'name': 'Road Damage',
            'icon': 'bi-cone-striped',
            'description': 'Report potholes, damaged pavements, broken speed breakers, or road hazards.',
        },
        {
            'name': 'Streetlight Issues',
            'icon': 'bi-lightbulb',
            'description': 'Report non-working streetlights, flickering poles, or dark street stretches.',
        },
        {
            'name': 'Drainage Problems',
            'icon': 'bi-water',
            'description': 'Report blocked drains, waterlogging, or open manhole hazards.',
        },
        {
            'name': 'Other',
            'icon': 'bi-exclamation-circle',
            'description': 'Report any other municipal or civic infrastructure issue in your area.',
        },
    ]
    return render(request, 'home.html', {'categories': categories})


def register(request):
    """Register a new citizen user account."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CitizenRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful! You can now log in with your credentials.')
            return redirect('login')
    else:
        form = CitizenRegistrationForm()

    return render(request, 'register.html', {'form': form})


def user_login(request):
    """Authenticate citizen or administrator using Django's built-in auth."""
    if request.user.is_authenticated:
        return redirect('admin_dashboard' if request.user.is_staff else 'dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        for field in form.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url:
                return redirect(next_url)
            if user.is_staff:
                return redirect('admin_dashboard')
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
        for field in form.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

    return render(request, 'login.html', {'form': form})


@login_required
def dashboard(request):
    """Citizen dashboard showing summary statistics and recent complaints."""
    user_complaints = Complaint.objects.filter(user=request.user)
    context = {
        **_get_complaint_stats(user_complaints),
        'recent_complaints': user_complaints[:5],
    }
    return render(request, 'dashboard.html', context)


@login_required
def submit_complaint(request):
    """Allow an authenticated citizen to submit a new complaint."""
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.user = request.user
            complaint.status = 'Pending'
            complaint.save()
            messages.success(
                request,
                f'Complaint #{complaint.id} submitted successfully and marked as Pending.',
            )
            return redirect('my_complaints')
    else:
        form = ComplaintForm()

    return render(request, 'submit_complaint.html', {'form': form})


@login_required
def my_complaints(request):
    """Display all complaints submitted by the currently logged-in citizen."""
    complaints = Complaint.objects.filter(user=request.user)
    return render(request, 'my_complaints.html', {'complaints': complaints})


@login_required
def complaint_detail(request, pk):
    """Display full details of a single complaint to its owner or an admin."""
    complaint = get_object_or_404(Complaint, pk=pk)
    if not request.user.is_staff and complaint.user != request.user:
        raise PermissionDenied('You can only view your own complaints.')
    return render(request, 'complaint_detail.html', {'complaint': complaint})


@staff_required
def admin_dashboard(request):
    """Administrator dashboard showing all complaints and system-wide statistics."""
    all_complaints = Complaint.objects.select_related('user').all()
    context = {
        **_get_complaint_stats(all_complaints),
        'complaints': all_complaints,
    }
    return render(request, 'admin_dashboard.html', context)


@staff_required
def update_complaint_status(request, pk):
    """Allow an administrator to update the status of a complaint."""
    complaint = get_object_or_404(Complaint.objects.select_related('user'), pk=pk)
    if request.method == 'POST':
        form = ComplaintStatusForm(request.POST, instance=complaint)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f'Complaint #{complaint.id} status updated to "{complaint.status}".',
            )
            return redirect('admin_dashboard')
    else:
        form = ComplaintStatusForm(instance=complaint)

    return render(request, 'update_status.html', {'form': form, 'complaint': complaint})


@staff_required
def delete_complaint(request, pk):
    """Allow an administrator to delete a complaint via POST."""
    complaint = get_object_or_404(Complaint, pk=pk)
    if request.method == 'POST':
        complaint_id = complaint.id
        complaint.delete()
        messages.success(request, f'Complaint #{complaint_id} has been deleted.')
    return redirect('admin_dashboard')
