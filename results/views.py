from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Sum
from .models import PollingUnit, Lga, Ward, Party, AnnouncedPuResult


def home(request):
    return render(request, 'results/home.html')


# ---------------------------------------------------------------
# Question 1: Display the result for any individual polling unit
# ---------------------------------------------------------------
def polling_unit_result(request):
    lgas = Lga.objects.all().defer('date_entered').order_by('lga_name')
    selected_lga = request.GET.get('lga_id')
    selected_ward = request.GET.get('ward_id')
    selected_pu = request.GET.get('pu_id')

    wards = Ward.objects.filter(lga_id=selected_lga).defer('date_entered').order_by('ward_name') if selected_lga else Ward.objects.none()
    polling_units = PollingUnit.objects.filter(ward_id=selected_ward).defer('date_entered').order_by('polling_unit_name') if selected_ward else PollingUnit.objects.none()

    results = None
    polling_unit = None
    total_votes = 0
    if selected_pu:
        polling_unit = PollingUnit.objects.filter(uniqueid=selected_pu).defer('date_entered').first()
        results = (AnnouncedPuResult.objects
                   .filter(polling_unit_uniqueid=str(selected_pu))
                   .order_by('-party_score'))
        total_votes = sum(r.party_score for r in results)

    context = {
        'lgas': lgas,
        'wards': wards,
        'polling_units': polling_units,
        'selected_lga': selected_lga,
        'selected_ward': selected_ward,
        'selected_pu': selected_pu,
        'polling_unit': polling_unit,
        'results': results,
        'total_votes': total_votes,
    }
    return render(request, 'results/polling_unit_result.html', context)


# ---------------------------------------------------------------
# Question 2: Summed total result of all polling units under an LGA
# (calculated live from announced_pu_results, NOT announced_lga_results)
# ---------------------------------------------------------------
def lga_summed_result(request):
    lgas = Lga.objects.all().defer('date_entered').order_by('lga_name')
    selected_lga = request.GET.get('lga_id')

    summed_results = None
    lga_obj = None
    total_votes = 0
    if selected_lga:
        lga_obj = Lga.objects.filter(lga_id=selected_lga).defer('date_entered').first()
        pu_ids = list(
            PollingUnit.objects.filter(lga_id=selected_lga).defer('date_entered').values_list('uniqueid', flat=True)
        )
        pu_ids_str = [str(x) for x in pu_ids]
        summed_results = (
            AnnouncedPuResult.objects
            .filter(polling_unit_uniqueid__in=pu_ids_str)
            .values('party_abbreviation')
            .annotate(total_score=Sum('party_score'))
            .order_by('-total_score')
        )
        total_votes = sum(r['total_score'] for r in summed_results)

    context = {
        'lgas': lgas,
        'selected_lga': selected_lga,
        'lga_obj': lga_obj,
        'summed_results': summed_results,
        'total_votes': total_votes,
    }
    return render(request, 'results/lga_summed_result.html', context)


# ---------------------------------------------------------------
# Question 3: Store results for ALL parties for a new polling unit
# ---------------------------------------------------------------
def new_polling_unit_result(request):
    lgas = Lga.objects.all().defer('date_entered').order_by('lga_name')
    parties = Party.objects.all().order_by('partyname')

    if request.method == 'POST':
        selected_lga = request.POST.get('lga_id')
        selected_ward = request.POST.get('ward_id')
        selected_pu = request.POST.get('pu_id')

        if not selected_pu:
            messages.error(request, 'Please select a polling unit.')
            return redirect('new_polling_unit_result')

        from django.utils import timezone
        saved_any = False
        for party in parties:
            score = request.POST.get(f'party_{party.id}')
            if score not in (None, ''):
                AnnouncedPuResult.objects.create(
                    polling_unit_uniqueid=str(selected_pu),
                    party_abbreviation=party.partyid,
                    party_score=int(score),
                    entered_by_user=request.POST.get('entered_by_user', 'web_user'),
                    date_entered=timezone.now(),
                    user_ip_address=request.META.get('REMOTE_ADDR', '0.0.0.0'),
                )
                saved_any = True

        if saved_any:
            messages.success(request, 'Polling unit results saved successfully.')
        else:
            messages.error(request, 'Enter at least one party score.')
        return redirect('new_polling_unit_result')

    context = {'lgas': lgas, 'parties': parties}
    return render(request, 'results/new_polling_unit_result.html', context)


# ---------------------------------------------------------------
# AJAX helpers for chained combo boxes
# ---------------------------------------------------------------
def ajax_load_wards(request):
    lga_id = request.GET.get('lga_id')
    wards = Ward.objects.filter(lga_id=lga_id).defer('date_entered').order_by('ward_name')
    return render(request, 'results/partials/ward_options.html', {'wards': wards})


def ajax_load_polling_units(request):
    ward_id = request.GET.get('ward_id')
    pus = PollingUnit.objects.filter(ward_id=ward_id).defer('date_entered').order_by('polling_unit_name')
    return render(request, 'results/partials/pu_options.html', {'polling_units': pus})
