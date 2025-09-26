"""
API views for batch selection and dispensing operations
"""
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils import timezone
import json
from django.shortcuts import get_object_or_404
from decimal import Decimal, InvalidOperation

from bmr.models import BMR, BMRMaterial
from raw_materials.models import (
    RawMaterial, RawMaterialBatch, MaterialDispensing, 
    MaterialDispensingItem, MaterialBatchAllocation
)
from raw_materials.models_transaction import InventoryTransaction
from raw_materials.utils import safe_decimal_conversion
# Import the direct utility function to update quantities
from raw_materials.dispensing_utils import update_material_quantities

# Make sure these imports are also available for explicit reference in multi-batch handling
RawMaterial = RawMaterial
RawMaterialBatch = RawMaterialBatch
MaterialBatchAllocation = MaterialBatchAllocation
InventoryTransaction = InventoryTransaction

@login_required
def get_bmr_materials(request, bmr_id):
    """
    API endpoint to get BMR materials for dispensing
    """
    try:
        bmr = get_object_or_404(BMR, pk=bmr_id)
        bmr_materials = BMRMaterial.objects.filter(bmr=bmr)
        
        # Get or create dispensing record
        dispensing, created = MaterialDispensing.objects.get_or_create(
            bmr=bmr,
            defaults={
                'status': 'pending',
                'dispensed_by': request.user
            }
        )
        
        # Get existing dispensing items
        dispensing_items = MaterialDispensingItem.objects.filter(dispensing=dispensing)
        
        # Create a mapping of material codes to dispensing status
        dispensed_materials = {}
        for item in dispensing_items:
            if item.is_dispensed:
                dispensed_materials[item.bmr_material.material_code] = True
        
        # Build response data
        materials = []
        for material in bmr_materials:
            # Find raw material
            raw_material = RawMaterial.objects.filter(material_code=material.material_code).first()
            
            if raw_material:
                materials.append({
                    'id': material.id,
                    'materialCode': material.material_code,
                    'materialName': material.material_name,
                    'requiredQuantity': str(material.required_quantity),
                    'unitOfMeasure': material.unit_of_measure,
                    'category': raw_material.get_category_display() if hasattr(raw_material, 'get_category_display') else '',
                    'isDispensed': material.material_code in dispensed_materials
                })
        
        return JsonResponse({
            'id': bmr.id,
            'batchNumber': bmr.batch_number,
            'productName': bmr.product.product_name,
            'productType': bmr.product.product_type,
            'batchSize': str(bmr.batch_size),
            'batchSizeUnit': bmr.batch_size_unit,
            'createdDate': bmr.created_date.strftime('%Y-%m-%d'),
            'status': bmr.status,
            'materials': materials
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@login_required
def get_available_batches(request, material_code):
    """
    API endpoint to get available batches for a material
    """
    try:
        # Log for debugging
        print(f"Looking for material with code: {material_code}")
        
        # Try to normalize the material code - strip any extra spaces, convert to uppercase
        normalized_code = material_code.strip().upper()
        print(f"Normalized material code: {normalized_code}")
        
        # First try exact match
        try:
            material = RawMaterial.objects.get(material_code=normalized_code)
        except RawMaterial.DoesNotExist:
            # If that fails, try case-insensitive match
            material = get_object_or_404(RawMaterial, material_code__iexact=normalized_code)
            
        print(f"Found material: {material.material_name} ({material.material_code})")
        
        # Get all batches with remaining quantity - including quarantined and under testing
        batches = RawMaterialBatch.objects.filter(
            material=material, 
            quantity_remaining__gt=0
        ).exclude(
            status__in=['depleted', 'disposed']
        ).order_by('expiry_date')
        
        print(f"Found {batches.count()} total batches for {material.material_code}")
        
        batch_data = []
        for batch in batches:
            # For UI display, determine if this batch is quarantined
            is_quarantined = batch.status == 'under_quarantine'
            is_testing = batch.status == 'under_testing' or batch.status == 'pending_qc'
            is_expired = batch.expiry_date < timezone.now().date()
            
            # Add status badge label for display
            status_display = batch.get_status_display()
            
            # Calculate testing percentages for visualization
            total_quantity = batch.quantity_received
            tested_quantity = batch.quantity_tested
            pending_test_quantity = batch.quantity_pending_test
            untested_quantity = total_quantity - tested_quantity - pending_test_quantity
            
            # Determine the quantity available for production (tested and approved)
            quantity_for_production = batch.quantity_tested if batch.status == 'approved' else 0
            
            batch_data.append({
                'id': batch.id,
                'batchNumber': batch.batch_number,
                'supplier': batch.supplier,
                'receivedDate': batch.received_date.strftime('%Y-%m-%d'),
                'manufacturingDate': batch.manufacturing_date.strftime('%Y-%m-%d') if batch.manufacturing_date else None,
                'expiryDate': batch.expiry_date.strftime('%Y-%m-%d'),
                'quantityRemaining': str(batch.quantity_remaining),
                'totalQuantity': str(batch.quantity_received),
                'quantityTested': str(batch.quantity_tested),
                'quantityPendingTest': str(batch.quantity_pending_test),
                'quantityUntested': str(untested_quantity),
                'quantityForProduction': str(quantity_for_production),
                'status': batch.status,
                'statusDisplay': status_display,
                'isQuarantined': is_quarantined,
                'isTesting': is_testing,
                'isExpired': is_expired,
                'quarantineReason': batch.quarantine_reason if is_quarantined else None,
                'quarantineDate': batch.quarantine_date.strftime('%Y-%m-%d') if batch.quarantine_date else None
            })
        
        return JsonResponse({
            'success': True,
            'material': {
                'id': material.id,
                'materialCode': material.material_code,
                'materialName': material.material_name,
                'unitOfMeasure': material.unit_of_measure,
                'category': material.get_category_display() if hasattr(material, 'get_category_display') else '',
            },
            'batches': batch_data
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@login_required
@require_POST
def save_material_dispensing(request, bmr_id):
    """
    API endpoint to save material dispensing for a BMR
    """
    try:
        # Parse request body
        print(f"Received dispensing request for BMR {bmr_id}")
        
        try:
            data = json.loads(request.body)
            print(f"Request data: {data}")
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            return JsonResponse({
                'success': False,
                'error': f'Invalid JSON data: {str(e)}'
            }, status=400)
            
        material_id = data.get('materialId')
        batches = data.get('batches', [])
        
        print(f"Material ID: {material_id}")
        print(f"Batches: {batches}")
        
        # Validate data
        if not material_id or not batches:
            print(f"Missing required data: material_id={material_id}, batches={batches}")
            return JsonResponse({
                'success': False, 
                'error': 'Missing required data: material_id or batches'
            }, status=400)
        
        # Get BMR material
        try:
            bmr_material = get_object_or_404(BMRMaterial, pk=material_id)
            print(f"Found BMR material: {bmr_material.material_name} (ID: {bmr_material.id})")
        except Exception as e:
            print(f"Error finding BMR material with ID {material_id}: {str(e)}")
            return JsonResponse({
                'success': False,
                'error': f"Material not found with ID {material_id}"
            }, status=400)
        
        # Get or create dispensing record
        try:
            bmr = get_object_or_404(BMR, pk=bmr_id)
            print(f"Found BMR: {bmr.batch_number} (ID: {bmr.id})")
            
            dispensing, created = MaterialDispensing.objects.get_or_create(
                bmr=bmr,
                defaults={
                    'status': 'pending',
                    'dispensed_by': request.user
                }
            )
            
            # Make sure the dispensing record has a reference number
            if not dispensing.dispensing_reference or dispensing.dispensing_reference.strip() == '':
                dispensing.dispensing_reference = f"DISP-{bmr.batch_number}-{timezone.now().strftime('%Y%m%d')}"
                dispensing.save(update_fields=['dispensing_reference'])
                print(f"Generated dispensing reference: {dispensing.dispensing_reference}")
                
            print(f"{'Created' if created else 'Found existing'} dispensing record for BMR {bmr.batch_number}")
            print(f"Dispensing reference: {dispensing.dispensing_reference}")
            
        except Exception as e:
            print(f"Error with BMR {bmr_id} or dispensing record: {str(e)}")
            return JsonResponse({
                'success': False,
                'error': f"Error with BMR or dispensing record: {str(e)}"
            }, status=400)
        
        # Get or create dispensing item
        dispensing_item, created = MaterialDispensingItem.objects.get_or_create(
            dispensing=dispensing,
            bmr_material=bmr_material,
            defaults={
                'required_quantity': bmr_material.required_quantity,
                'dispensed_quantity': Decimal('0'),
                'is_dispensed': False
            }
        )
        
        # Check if we're using a single batch or multiple batches
        if len(batches) == 1:
            # Single batch dispensing
            batch_data = batches[0]
            print(f"Processing single batch: {batch_data}")
            
            # Validate batch data structure
            if 'batchId' not in batch_data or 'quantity' not in batch_data:
                print(f"Invalid batch data format: {batch_data}")
                return JsonResponse({
                    'success': False,
                    'error': 'Invalid batch data format. Each batch must include batchId and quantity.'
                }, status=400)
                
            # Validate batch_id is present and is a positive integer
            if 'batchId' not in batch_data:
                print(f"Missing batchId in batch data: {batch_data}")
                return JsonResponse({
                    'success': False,
                    'error': 'Missing batch ID in request data'
                }, status=400)
                
            try:
                batch_id = int(batch_data['batchId'])
                if batch_id <= 0:
                    print(f"Invalid batch ID (not positive): {batch_id}")
                    return JsonResponse({
                        'success': False,
                        'error': f'Invalid batch ID: {batch_id} (must be positive)'
                    }, status=400)
            except (ValueError, TypeError) as e:
                print(f"Error converting batch ID to integer: {str(e)}")
                return JsonResponse({
                    'success': False,
                    'error': f'Invalid batch ID format: {batch_data["batchId"]}'
                }, status=400)
            
            try:
                quantity = safe_decimal_conversion(batch_data['quantity'])
                print(f"Converted quantity: {quantity}")
            except Exception as e:
                print(f"Error converting quantity: {str(e)}")
                return JsonResponse({
                    'success': False,
                    'error': f'Invalid quantity format: {str(e)}'
                }, status=400)
            
            # Try to find the batch with the given ID - flattening the nested try/except
            try:
                material_batch = RawMaterialBatch.objects.get(pk=batch_id)
                print(f"Found batch: {material_batch.batch_number} with {material_batch.quantity_remaining} remaining")
            except RawMaterialBatch.DoesNotExist:
                print(f"Batch not found with ID {batch_id}")
                return JsonResponse({
                    'success': False,
                    'error': f'Batch not found with ID {batch_id}'
                }, status=404)
            except Exception as e:
                print(f"Error finding batch with ID {batch_id}: {str(e)}")
                return JsonResponse({
                    'success': False,
                    'error': f'Error processing batch with ID {batch_id}: {str(e)}'
                }, status=400)
            
            # Verify batch has enough quantity
            if material_batch.quantity_remaining < quantity:
                print(f"Insufficient quantity: requested {quantity}, available {material_batch.quantity_remaining}")
                return JsonResponse({
                    'success': False,
                    'error': f'Insufficient quantity in batch {material_batch.batch_number}'
                }, status=400)
                
            print(f"Batch has enough quantity: requested {quantity}, available {material_batch.quantity_remaining}")
            
            # Update dispensing item
            try:
                print(f"Updating dispensing item with quantity {quantity}")
                dispensing_item.dispensed_quantity = quantity
                dispensing_item.is_multi_batch = False
                dispensing_item.material_batch = material_batch
                dispensing_item.save()
                print(f"Dispensing item updated successfully: {dispensing_item.id}")
            except Exception as e:
                print(f"Error updating dispensing item: {str(e)}")
                return JsonResponse({
                    'success': False,
                    'error': f'Error updating dispensing item: {str(e)}'
                }, status=400)
            
            # Create batch allocation record
            try:
                print(f"Creating batch allocation record for item {dispensing_item.id}, batch {material_batch.id}")
                allocation = MaterialBatchAllocation.objects.create(
                    dispensing_item=dispensing_item,
                    material_batch=material_batch,
                    allocated_quantity=quantity,
                    dispensed_quantity=quantity,  # Set dispensed quantity equal to allocated quantity
                    is_dispensed=True  # Set the is_dispensed flag
                )
                print(f"Allocation created successfully: {allocation.id}")
            except Exception as e:
                print(f"Error creating batch allocation: {str(e)}")
                return JsonResponse({
                    'success': False,
                    'error': f'Error creating batch allocation: {str(e)}'
                }, status=400)
            
            # Use the utility function to update quantities and create transaction records
            try:
                print(f"Updating material quantities for item {dispensing_item.id}")
                success = update_material_quantities(dispensing_item)
                if not success:
                    print(f"Failed to update quantities for batch {material_batch.batch_number}")
                    return JsonResponse({
                        'success': False,
                        'error': f'Failed to update quantities for batch {material_batch.batch_number}'
                    }, status=400)
                print("Material quantities updated successfully")
                
                # Everything succeeded, so return a success response
                return JsonResponse({
                    'success': True,
                    'message': f'Successfully dispensed {quantity} {material_batch.material.unit_of_measure} of {material_batch.material.material_name} from batch {material_batch.batch_number}'
                })
            except Exception as e:
                print(f"Error updating material quantities: {str(e)}")
                return JsonResponse({
                    'success': False, 
                    'error': f'Error updating material quantities: {str(e)}'
                }, status=400)
                
        else:
            # Multi-batch dispensing
            dispensing_item.is_multi_batch = True
            dispensing_item.dispensed_quantity = Decimal('0')
            dispensing_item.save()
            
            # Delete existing allocations
            MaterialBatchAllocation.objects.filter(dispensing_item=dispensing_item).delete()
            
            # Create new allocations for each batch
            total_quantity = Decimal('0')
            
            for batch_data in batches:
                # Validate batch_id
                if 'batchId' not in batch_data:
                    print(f"Missing batchId in batch data: {batch_data}")
                    return JsonResponse({
                        'success': False,
                        'error': 'Missing batch ID in request data'
                    }, status=400)
                    
                try:
                    batch_id = int(batch_data['batchId'])
                    if batch_id <= 0:
                        print(f"Invalid batch ID (not positive): {batch_id}")
                        return JsonResponse({
                            'success': False,
                            'error': f'Invalid batch ID: {batch_id} (must be positive)'
                        }, status=400)
                except (ValueError, TypeError) as e:
                    print(f"Error converting batch ID to integer: {str(e)}")
                    return JsonResponse({
                        'success': False,
                        'error': f'Invalid batch ID format: {batch_data["batchId"]}'
                    }, status=400)
                
                # Validate and convert quantity
                try:
                    quantity = safe_decimal_conversion(batch_data['quantity'])
                except Exception as e:
                    print(f"Error converting quantity: {str(e)}")
                    return JsonResponse({
                        'success': False,
                        'error': f'Invalid quantity format: {str(e)}'
                    }, status=400)
                
                # Get the batch
                try:
                    material_batch = RawMaterialBatch.objects.get(pk=batch_id)
                    print(f"Found batch: {material_batch.batch_number} with {material_batch.quantity_remaining} remaining")
                except RawMaterialBatch.DoesNotExist:
                    print(f"Batch not found with ID {batch_id}")
                    return JsonResponse({
                        'success': False,
                        'error': f'Batch not found with ID {batch_id}'
                    }, status=404)
                
                # Verify batch has enough quantity
                if material_batch.quantity_remaining < quantity:
                    return JsonResponse({
                        'success': False,
                        'error': f'Insufficient quantity in batch {material_batch.batch_number}'
                    }, status=400)
                
                # Create batch allocation
                allocation = MaterialBatchAllocation.objects.create(
                    dispensing_item=dispensing_item,
                    material_batch=material_batch,
                    allocated_quantity=quantity,
                    dispensed_quantity=quantity,  # Set dispensed quantity equal to allocated quantity
                    is_dispensed=True  # Set the is_dispensed flag
                )
                
                # Create transaction record for this batch allocation
                try:
                    # Using the correct field names from InventoryTransaction model
                    transaction = InventoryTransaction.objects.create(
                        material_batch=material_batch,  # This is correct based on model
                        transaction_type='dispensed',
                        quantity=quantity,
                        user=request.user,  # Changed from performed_by to user
                        notes=f"Dispensed for BMR {bmr.bmr_number} (multi-batch allocation)"
                    )
                    print(f"Transaction record created successfully: {transaction.id}")
                except Exception as e:
                    print(f"Error creating transaction record: {str(e)}")
                    return JsonResponse({
                        'success': False,
                        'error': f'Error creating transaction record: {str(e)}'
                    }, status=500)
                
                # Update batch quantity with robust handling
                try:
                    # Use the already imported Decimal from the top of the file
                    old_quantity = material_batch.quantity_remaining
                    print(f"[Batch ID {batch_id}] Current quantity: {old_quantity}, type: {type(old_quantity)}")
                    
                    # Make sure we're using Decimal for precision
                    try:
                        if not isinstance(old_quantity, Decimal):
                            old_quantity = Decimal(str(old_quantity))
                            print(f"[Batch ID {batch_id}] Converted old quantity to Decimal: {old_quantity}")
                    except (TypeError, InvalidOperation) as e:
                        print(f"[Batch ID {batch_id}] Error converting old quantity to Decimal: {str(e)}")
                        return JsonResponse({
                            'success': False,
                            'error': f'Invalid batch quantity format in batch {material_batch.batch_number}: {str(e)}'
                        }, status=400)
                    
                    try:
                        if not isinstance(quantity, Decimal):
                            quantity = Decimal(str(quantity))
                            print(f"[Batch ID {batch_id}] Converted quantity to Decimal: {quantity}")
                    except (TypeError, InvalidOperation) as e:
                        print(f"[Batch ID {batch_id}] Error converting quantity to Decimal: {str(e)}")
                        return JsonResponse({
                            'success': False,
                            'error': f'Invalid quantity format for batch {material_batch.batch_number}: {str(e)}'
                        }, status=400)
                        
                    try:
                        new_quantity = old_quantity - quantity
                        print(f"[Batch ID {batch_id}] Calculation: {old_quantity} - {quantity} = {new_quantity}")
                    except Exception as e:
                        print(f"[Batch ID {batch_id}] Error calculating new quantity: {str(e)}")
                        return JsonResponse({
                            'success': False,
                            'error': f'Error calculating new quantity for batch {material_batch.batch_number}: {str(e)}'
                        }, status=400)
                    
                    if new_quantity < 0:
                        print(f"[Batch ID {batch_id}] Insufficient quantity: {old_quantity} < {quantity}")
                        return JsonResponse({
                            'success': False,
                            'error': f'Insufficient quantity in batch {material_batch.batch_number}'
                        }, status=400)
                        
                    # Use the Django ORM for model update
                    from django.db import transaction
                    
                    # Ensure we have the right types
                    try:
                        if isinstance(new_quantity, Decimal):
                            new_quantity_value = new_quantity
                        else:
                            new_quantity_value = Decimal(str(new_quantity))
                        print(f"[Batch ID {batch_id}] Final new quantity: {new_quantity_value}, type: {type(new_quantity_value)}")
                    except Exception as e:
                        print(f"[Batch ID {batch_id}] Error preparing new quantity value: {str(e)}")
                        return JsonResponse({
                            'success': False,
                            'error': f'Error preparing new quantity value for batch {material_batch.batch_number}: {str(e)}'
                        }, status=400)
                    
                    print(f"[Batch ID {batch_id}] Attempting to update batch {material_batch.batch_number} from {old_quantity} to {new_quantity_value}")
                    
                    # Use a direct update that bypasses validation but uses ORM
                    try:
                        with transaction.atomic():
                            result = RawMaterialBatch.objects.filter(id=material_batch.id).update(quantity_remaining=new_quantity_value)
                            print(f"[Batch ID {batch_id}] Update result: {result} row(s) affected")
                            
                            if result != 1:
                                print(f"[Batch ID {batch_id}] ERROR: Update affected {result} rows instead of 1")
                                return JsonResponse({
                                    'success': False,
                                    'error': f'Failed to update quantities for batch {material_batch.batch_number}'
                                }, status=400)
                        
                        # Refresh the object
                        material_batch.refresh_from_db()
                        print(f"[Batch ID {batch_id}] Updated batch {material_batch.batch_number} quantity: {old_quantity} -> {material_batch.quantity_remaining}")
                    except Exception as e:
                        print(f"[Batch ID {batch_id}] Database error updating batch quantity: {str(e)}")
                        return JsonResponse({
                            'success': False,
                            'error': f'Database error updating batch {material_batch.batch_number}: {str(e)}'
                        }, status=500)
                except Exception as e:
                    print(f"[Batch ID {batch_id}] Unexpected error updating batch quantity: {str(e)}")
                    return JsonResponse({
                        'success': False,
                        'error': f'Failed to update quantities for batch {material_batch.batch_number}'
                    }, status=400)
                
                # Add to total
                total_quantity += quantity
            
            # Update dispensing item with total quantity
            dispensing_item.dispensed_quantity = total_quantity
            dispensing_item.save()
            
            # Use the utility function to update quantities and create transaction records for multi-batch
            # Since multi-batch items don't have a single material_batch, we handle them differently
            # by creating transactions for each batch allocation
            dispensing_item.is_dispensed = True
            dispensing_item.dispensed_date = timezone.now()
            dispensing_item.save()
            
            # Everything succeeded, so return a success response
            return JsonResponse({
                'success': True,
                'message': f'Successfully dispensed {bmr_material.material_name} (multi-batch)'
            })
        
        # This part should never be reached in normal execution since both if/else branches return
        print("WARNING: Reached end of save_material_dispensing without returning a response")
        return JsonResponse({
            'success': True,
            'message': f'Successfully dispensed {bmr_material.material_name}'
        })
        
    except InvalidOperation as e:
        return JsonResponse({
            'success': False,
            'error': f'Invalid quantity format: {str(e)}'
        }, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@login_required
@require_POST
def complete_dispensing(request, bmr_id):
    """
    API endpoint to complete dispensing for a BMR
    """
    try:
        # Get dispensing record
        bmr = get_object_or_404(BMR, pk=bmr_id)
        dispensing = get_object_or_404(MaterialDispensing, bmr=bmr)
        
        # Check if all items are dispensed
        items = MaterialDispensingItem.objects.filter(dispensing=dispensing)
        
        for item in items:
            if not item.is_dispensed:
                return JsonResponse({
                    'success': False,
                    'error': f'Material {item.bmr_material.material_name} has not been dispensed yet'
                }, status=400)
        
        # Update dispensing record
        dispensing.status = 'completed'
        dispensing.save()
        
        # Update BMR phase if needed
        try:
            from workflow.models import BatchPhaseExecution
            # Find the dispensing phase for this BMR
            phase = BatchPhaseExecution.objects.filter(
                bmr=bmr,
                phase__phase_name='material_dispensing',
                status__in=['pending', 'in_progress']
            ).first()
            
            if phase:
                if phase.status == 'pending':
                    phase.status = 'in_progress'
                    phase.started_by = request.user
                    phase.started_date = timezone.now()
                    phase.save()
                
                # Don't complete the phase automatically, let the user do it from UI
        except Exception as phase_error:
            # Log the error but don't fail the request
            print(f"Error updating phase: {str(phase_error)}")
        
        return JsonResponse({
            'success': True,
            'message': 'Dispensing completed successfully'
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)