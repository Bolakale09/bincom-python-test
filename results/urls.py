from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('polling-unit-result/', views.polling_unit_result, name='polling_unit_result'),
    path('lga-summed-result/', views.lga_summed_result, name='lga_summed_result'),
    path('new-polling-unit-result/', views.new_polling_unit_result, name='new_polling_unit_result'),
    path('ajax/load-wards/', views.ajax_load_wards, name='ajax_load_wards'),
    path('ajax/load-polling-units/', views.ajax_load_polling_units, name='ajax_load_polling_units'),
]
