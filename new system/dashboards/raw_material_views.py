def raw_material_qc_test_detail(request, test_id):
    """View for displaying raw material QC test details."""
    from raw_materials.models import RawMaterialQC
    from django.shortcuts import get_object_or_404, render, redirect
    from django.contrib import messages
    from django.contrib.auth.decorators import login_required
    
    # Check user permissions - allow QC, admin roles and staff
    if request.user.role not in ['qc', 'admin', 'store_manager', 'superadmin'] and not request.user.is_staff:
        messages.error(request, 'Access denied. QC, Admin or Store Manager role required.')
        return redirect('dashboards:dashboard_home')
        
    # Get QC test
    qc_test = get_object_or_404(RawMaterialQC, id=test_id)
    
    # Prepare context with all necessary variables
    context = {
        'qc_test': qc_test,
        'test': qc_test,  # Include both variable names for compatibility
        'batch': qc_test.material_batch,
        'test_type': 'raw_material',
        # Add material object to context to match what the template expects
        'material': qc_test.material_batch.material,
    }
    
    # Use app-specific template path to avoid confusion with templates in the global templates dir
    template_path = 'raw_materials/qc_test_detail.html'
    return render(request, template_path, context)