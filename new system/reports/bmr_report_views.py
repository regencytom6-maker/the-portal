from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse
from bmr.models import BMR, BMRMaterial
from workflow.models import BatchPhaseExecution
from django.template.loader import render_to_string
import datetime

def is_admin_or_qa(user):
    """Check if user is admin, staff or QA role"""
    return user.is_staff or user.is_superuser or user.role in ['admin', 'qa']

@login_required
@user_passes_test(is_admin_or_qa)
def bmr_report_list(request):
    """Show list of BMRs available for report generation"""
    bmrs = BMR.objects.all().select_related('product', 'created_by').order_by('-created_date')
    
    context = {
        'bmrs': bmrs,
        'page_title': 'BMR Reports'
    }
    
    return render(request, 'reports/bmr_report_list.html', context)

@login_required
@user_passes_test(is_admin_or_qa)
def generate_bmr_report(request, bmr_id):
    """Generate a comprehensive BMR report for a specific batch"""
    bmr = get_object_or_404(BMR.objects.select_related(
        'product', 'created_by', 'approved_by'
    ), id=bmr_id)
    
    # Get all materials
    materials = BMRMaterial.objects.filter(bmr=bmr).select_related('dispensed_by')
    
    # Get all phase executions
    phases = BatchPhaseExecution.objects.filter(bmr=bmr).select_related(
        'phase', 'started_by', 'completed_by', 'machine_used', 'qc_approved_by'
    ).order_by('phase__phase_order')
    
    # Group phases by status
    completed_phases = [p for p in phases if p.status == 'completed']
    pending_phases = [p for p in phases if p.status == 'pending']
    in_progress_phases = [p for p in phases if p.status == 'in_progress']
    failed_phases = [p for p in phases if p.status == 'failed']
    
    # Calculate manufacturing metrics
    manufacturing_time = None
    if bmr.actual_start_date:
        end_time = bmr.actual_completion_date or datetime.datetime.now()
        manufacturing_time = (end_time - bmr.actual_start_date).total_seconds() / 3600  # hours
    
    # Machine utilization
    machines_used = {}
    for phase in completed_phases:
        if phase.machine_used:
            machine_name = phase.machine_used.name
            if machine_name not in machines_used:
                machines_used[machine_name] = {
                    'total_hours': 0,
                    'phases': []
                }
            
            if phase.started_date and phase.completed_date:
                duration = (phase.completed_date - phase.started_date).total_seconds() / 3600
                machines_used[machine_name]['total_hours'] += duration
                machines_used[machine_name]['phases'].append({
                    'phase_name': phase.phase.get_phase_name_display(),
                    'hours': round(duration, 2)
                })
    
    # Generate context for template
    context = {
        'bmr': bmr,
        'materials': materials,
        'phases': phases,
        'completed_phases': completed_phases,
        'pending_phases': pending_phases,
        'in_progress_phases': in_progress_phases,
        'failed_phases': failed_phases,
        'manufacturing_time': round(manufacturing_time, 2) if manufacturing_time else None,
        'machines_used': machines_used,
        'report_date': datetime.datetime.now(),
        'product': bmr.product,
        'request': request,  # Include request to get host for absolute URLs
    }
    
    # Handle export formats
    export_format = request.GET.get('format')
    
    if export_format == 'word':
        # Generate HTML content
        html_content = render_to_string('reports/bmr_report_word.html', context)
        
        # Create the HTTP response with proper headers for Word
        response = HttpResponse(html_content, content_type='application/vnd.ms-word')
        filename = f"BMR_Report_{bmr.batch_number}_{datetime.date.today().strftime('%Y%m%d')}.doc"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    
    if export_format == 'excel':
        # Redirect to Excel export view
        return redirect('reports:export_bmr_excel', bmr_id=bmr_id)
    
    # Default to HTML view
    return render(request, 'reports/bmr_report.html', context)