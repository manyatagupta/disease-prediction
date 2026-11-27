import os
import re
import csv
import json
from datetime import timedelta
from collections import Counter
import joblib
import pandas as pd
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Disease, Symptom, PredictionHistory
from django.conf import settings
from .apps import PredictorConfig
from django.core.paginator import Paginator
from django.db.models import Count, Avg, Q
from django.http import JsonResponse, HttpResponse
from .pdf_generator import generate_prediction_pdf
from .symptom_categories import get_categorized_symptoms_data
from .medication_safety import MEDICATION_CATALOG, evaluate_medication_safety

def home_view(request):
    return render(request, 'predictor/home.html')

@login_required
def history_view(request):
    base_history = PredictionHistory.objects.filter(user=request.user)
    
    # Global summary metrics for this user
    total_predictions = base_history.count()
    avg_conf = base_history.aggregate(Avg('confidence'))['confidence__avg']
    avg_confidence = round(avg_conf, 1) if avg_conf else 0.0
    
    most_frequent_record = base_history.values('predicted_disease').annotate(count=Count('id')).order_by('-count').first()
    most_frequent_disease = most_frequent_record['predicted_disease'] if most_frequent_record else None
    most_frequent_count = most_frequent_record['count'] if most_frequent_record else 0

    highest_confidence_record = base_history.order_by('-confidence').first()
    highest_confidence = round(highest_confidence_record.confidence, 1) if highest_confidence_record else 0.0

    # Analytics: Chronological trend data (up to last 15 assessments)
    trend_qs = base_history.order_by('date')
    if trend_qs.count() > 15:
        trend_qs = trend_qs[trend_qs.count() - 15:]
    
    trend_labels = [item.date.strftime('%b %d') for item in trend_qs]
    trend_scores = [round(item.confidence, 1) for item in trend_qs]
    trend_diseases = [item.predicted_disease for item in trend_qs]

    # Analytics: Symptom frequency distribution
    symptom_counter = Counter()
    for item in base_history:
        for s in item.symptoms_selected.split(','):
            clean_s = s.strip().title()
            if clean_s:
                symptom_counter[clean_s] += 1
    
    top_symptoms_data = symptom_counter.most_common(6)
    top_symptom_labels = [item[0] for item in top_symptoms_data]
    top_symptom_counts = [item[1] for item in top_symptoms_data]

    # Analytics: Condition category distribution
    disease_counts = base_history.values('predicted_disease').annotate(count=Count('id')).order_by('-count')[:5]
    dist_labels = [d['predicted_disease'] for d in disease_counts]
    dist_counts = [d['count'] for d in disease_counts]

    # Search and Filter on history list
    filtered_history = base_history
    
    search_query = request.GET.get('search', '').strip()
    if search_query:
        filtered_history = filtered_history.filter(
            Q(predicted_disease__icontains=search_query) |
            Q(symptoms_selected__icontains=search_query)
        )

    timeframe = request.GET.get('timeframe', 'all')
    now = timezone.now()
    if timeframe == '7d':
        filtered_history = filtered_history.filter(date__gte=now - timedelta(days=7))
    elif timeframe == '30d':
        filtered_history = filtered_history.filter(date__gte=now - timedelta(days=30))
    elif timeframe == '90d':
        filtered_history = filtered_history.filter(date__gte=now - timedelta(days=90))

    confidence_filter = request.GET.get('confidence', 'all')
    if confidence_filter == 'high':
        filtered_history = filtered_history.filter(confidence__gte=80)
    elif confidence_filter == 'moderate':
        filtered_history = filtered_history.filter(confidence__gte=50, confidence__lt=80)
    elif confidence_filter == 'low':
        filtered_history = filtered_history.filter(confidence__lt=50)

    sort_order = request.GET.get('sort', 'newest')
    if sort_order == 'oldest':
        filtered_history = filtered_history.order_by('date')
    elif sort_order == 'confidence_high':
        filtered_history = filtered_history.order_by('-confidence')
    elif sort_order == 'confidence_low':
        filtered_history = filtered_history.order_by('confidence')
    else:
        filtered_history = filtered_history.order_by('-date')

    # Pagination
    paginator = Paginator(filtered_history, 10)
    page_number = request.GET.get('page')
    history_page = paginator.get_page(page_number)

    active_filters = (1 if search_query else 0) + (1 if timeframe != 'all' else 0) + (1 if confidence_filter != 'all' else 0) + (1 if sort_order != 'newest' else 0)

    context = {
        'history': history_page,
        'total_predictions': total_predictions,
        'filtered_count': filtered_history.count(),
        'most_frequent_disease': most_frequent_disease,
        'most_frequent_count': most_frequent_count,
        'avg_confidence': avg_confidence,
        'highest_confidence': highest_confidence,
        'search_query': search_query,
        'timeframe': timeframe,
        'confidence_filter': confidence_filter,
        'sort_order': sort_order,
        'active_filters': active_filters,
        # Chart JSON data
        'trend_labels_json': json.dumps(trend_labels),
        'trend_scores_json': json.dumps(trend_scores),
        'trend_diseases_json': json.dumps(trend_diseases),
        'top_symptom_labels_json': json.dumps(top_symptom_labels),
        'top_symptom_counts_json': json.dumps(top_symptom_counts),
        'dist_labels_json': json.dumps(dist_labels),
        'dist_counts_json': json.dumps(dist_counts),
    }
    return render(request, 'predictor/history.html', context)

@login_required
def delete_history_item(request, item_id):
    if request.method == 'POST':
        item = PredictionHistory.objects.filter(id=item_id, user=request.user).first()
        if item:
            item.delete()
            messages.success(request, "Prediction record deleted successfully.")
        else:
            messages.error(request, "Record not found.")
    return redirect('predictor:history')

@login_required
def clear_history(request):
    if request.method == 'POST':
        PredictionHistory.objects.filter(user=request.user).delete()
        messages.success(request, "All prediction history has been cleared.")
    return redirect('predictor:history')

@login_required
def checker_view(request):
    # Load symptoms list for the form
    symptoms = Symptom.objects.all().order_by('name')
    
    if request.method == 'POST':
        selected_symptoms = request.POST.getlist('symptoms')
        if not selected_symptoms:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({'success': False, 'error': 'Please select at least one symptom.'})
            messages.error(request, "Please select at least one symptom.")
            return redirect('predictor:checker')
            
        from .services import make_prediction, PredictionError
        try:
            results = make_prediction(selected_symptoms)
        except PredictionError as e:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({'success': False, 'error': str(e)})
            messages.error(request, str(e))
            return redirect('predictor:checker')
        
        disease_obj = results['disease_obj']
        
        prediction_id = None
        if request.user.is_authenticated:
            history_obj = PredictionHistory.objects.create(
                user=request.user,
                predicted_disease=results['predicted_disease'],
                confidence=results['confidence_score'],
                symptoms_selected=", ".join(selected_symptoms)
            )
            prediction_id = history_obj.id
            
        # Pharmacological safety advisory for predicted condition
        common_screening_drugs = ['ibuprofen', 'aspirin', 'naproxen', 'pseudoephedrine', 'propranolol', 'prednisone', 'acetaminophen', 'lisinopril', 'metformin']
        med_safety_advisory = evaluate_medication_safety(results['predicted_disease'], common_screening_drugs)

        context = {
            'predicted_disease': results['predicted_disease'],
            'confidence_score': results['confidence_score'],
            'disease_info': disease_obj,
            'low_confidence_warning': results['low_confidence_warning'],
            'chart_labels': results['chart_labels'],
            'chart_data': results['chart_data'],
            'selected_symptoms': selected_symptoms,
            'top_3': results['top_3'],
            'differential_matrix': results.get('differential_matrix'),
            'med_safety_advisory': med_safety_advisory,
            'key_symptoms': results['key_symptoms'],
            'prediction_id': prediction_id,
            'is_emergency': results.get('is_emergency', False),
            'emergency_level': results.get('emergency_level', 'STANDARD'),
            'emergency_flags': results.get('emergency_flags', []),
            'emergency_instructions': results.get('emergency_instructions', ''),
            'risk_tier': results.get('risk_tier', 'MODERATE'),
            'urgency_timeframe': results.get('urgency_timeframe', 'Within 2 to 3 Days'),
            'risk_summary': results.get('risk_summary', '')
        }
        
        # Check if request is AJAX
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            import json as json_lib
            from django.http import JsonResponse
            return JsonResponse({
                'success': True,
                'prediction_id': prediction_id,
                'predicted_disease': results['predicted_disease'],
                'confidence_score': results['confidence_score'],
                'severity': getattr(disease_obj, 'severity', 'Moderate') if disease_obj else 'Moderate',
                'description': disease_obj.description if disease_obj else 'No description available.',
                'precautions': disease_obj.precautions if disease_obj else 'Consult a doctor.',
                'specialist': getattr(disease_obj, 'recommended_doctor', 'General Physician') if disease_obj else 'General Physician',
                'low_confidence': results['low_confidence_warning'],
                'chart_labels': json_lib.loads(results['chart_labels']),
                'chart_data': json_lib.loads(results['chart_data']),
                'top_3': results['top_3'],
                'differential_matrix': results.get('differential_matrix'),
                'med_safety_advisory': med_safety_advisory,
                'key_symptoms': results['key_symptoms'],
                'is_emergency': results.get('is_emergency', False),
                'emergency_level': results.get('emergency_level', 'STANDARD'),
                'emergency_flags': results.get('emergency_flags', []),
                'emergency_instructions': results.get('emergency_instructions', ''),
                'risk_tier': results.get('risk_tier', 'MODERATE'),
                'urgency_timeframe': results.get('urgency_timeframe', 'Within 2 to 3 Days'),
                'risk_summary': results.get('risk_summary', '')
            })
            
        return render(request, 'predictor/results.html', context)
        
    symptoms_qs = Symptom.objects.all().order_by('name')
    categorized_symptoms, categories, presets = get_categorized_symptoms_data(symptoms_qs)
    
    return render(request, 'predictor/checker.html', {
        'symptoms': categorized_symptoms,
        'categories': categories,
        'presets': presets,
        'total_symptoms_count': len(categorized_symptoms)
    })

@login_required
def submit_feedback(request):
    if request.method == 'POST':
        import json as json_lib
        try:
            data = json_lib.loads(request.body)
            prediction_id = data.get('prediction_id')
            is_helpful = data.get('is_helpful')
            
            if prediction_id and is_helpful is not None:
                history = PredictionHistory.objects.filter(id=prediction_id, user=request.user).first()
                if history:
                    history.is_helpful = is_helpful
                    history.save()
                    return JsonResponse({'success': True})
        except Exception:
            pass
    return JsonResponse({'success': False}, status=400)

@login_required
def download_report_pdf(request, prediction_id):
    """
    Renders and serves a downloadable clinical diagnostic PDF report for a given PredictionHistory item.
    Supports ?preview=1 to display inline in browser tab.
    """
    history_item = get_object_or_404(PredictionHistory, id=prediction_id, user=request.user)
    
    try:
        pdf_bytes = generate_prediction_pdf(history_item, request_user=request.user)
    except Exception as e:
        messages.error(request, f"Unable to generate clinical PDF report: {e}")
        return redirect('predictor:history')
        
    slug_name = re.sub(r'[^a-zA-Z0-9_-]', '_', history_item.predicted_disease).strip('_')
    filename = f"MediPredict_Report_{slug_name}_{history_item.id}.pdf"
    
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    if request.GET.get('preview') == '1':
        response['Content-Disposition'] = f'inline; filename="{filename}"'
    else:
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

@login_required
def export_history_csv(request):
    """
    Exports the user's complete health assessment history as a downloadable CSV.
    """
    history_items = PredictionHistory.objects.filter(user=request.user).order_by('-date')
    
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    filename = f"MediPredict_Health_History_{request.user.username}_{timezone.now().strftime('%Y%m%d')}.csv"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow(['Record ID', 'Assessment Date', 'Predicted Condition', 'Confidence (%)', 'Reported Symptoms', 'User Feedback'])

    for item in history_items:
        feedback_status = "Helpful" if item.is_helpful is True else ("Needs Work" if item.is_helpful is False else "No Feedback")
        writer.writerow([
            f"MP-{item.id:06d}",
            item.date.strftime("%Y-%m-%d %H:%M:%S"),
            item.predicted_disease,
            f"{item.confidence:.2f}",
            item.symptoms_selected,
            feedback_status
        ])

    return response


def medication_safety_view(request):
    """
    Renders the Medication Safety & Contraindication Advisory suite.
    Accepts GET (view suite) and POST (AJAX safety audit).
    Supports ?disease=<condition_name> to pre-populate condition from history or checker.
    """
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        import json as json_lib
        try:
            body = json_lib.loads(request.body)
            disease_name = body.get('disease_name', '').strip()
            medications = body.get('medications', [])
            
            if not disease_name:
                return JsonResponse({'success': False, 'error': 'Please specify a medical condition to check against.'})
            if not medications:
                return JsonResponse({'success': False, 'error': 'Please select at least one medication to evaluate.'})
                
            audit_result = evaluate_medication_safety(disease_name, medications)
            return JsonResponse({'success': True, 'audit': audit_result})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)

    # Initial condition from query param or user's latest prediction
    initial_disease = request.GET.get('disease', '').strip()
    if not initial_disease and request.user.is_authenticated:
        latest = PredictionHistory.objects.filter(user=request.user).order_by('-date').first()
        if latest:
            initial_disease = latest.predicted_disease

    # Available diseases for dropdown/autocomplete
    available_diseases = list(Disease.objects.all().order_by('name').values_list('name', flat=True)[:150])

    context = {
        'medication_catalog': MEDICATION_CATALOG,
        'initial_disease': initial_disease,
        'available_diseases': available_diseases
    }
    return render(request, 'predictor/medication_safety.html', context)

