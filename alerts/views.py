from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from accounts.decorators import role_required
from .models import Alert

@role_required('medical', 'admin')
def resolve_alert_view(request, alert_id):
    alert = get_object_or_404(Alert, pk=alert_id)
    alert.resolved = True
    alert.save()
    messages.success(request, f"Alert #{alert.id} resolved.")
    return redirect('medical_alerts')
