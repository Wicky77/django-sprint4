from django.shortcuts import render
from django.views.generic import TemplateView

from .models import Rule


class AboutView(TemplateView):
    template_name = 'pages/about.html'


class RulesView(TemplateView):
    template_name = 'pages/rules.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['rules'] = Rule.objects.filter(
            is_published=True
        ).order_by('order', 'id')
        return context


def permission_denied(request, reason=""):
    return render(request, 'pages/403csrf.html', status=403)


def page_not_found(request, exception):
    return render(request, 'pages/404.html', status=404)


def server_error(request):
    return render(request, 'pages/500.html', status=500)
