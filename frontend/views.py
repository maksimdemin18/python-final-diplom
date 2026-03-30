from django.views.generic import TemplateView


class FrontendIndexView(TemplateView):
    template_name = 'frontend/index.html'
