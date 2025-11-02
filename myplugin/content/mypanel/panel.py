from django.utils.translation import gettext_lazy as _
import horizon
from django.urls import include, path


class MyPanel(horizon.Panel):
    name = _("My Panel")
    slug = "mypanel"

    def get_context_data(self):
        # Header context 확장
        context = super().get_context_data()
        context['custom_header_data'] = self.get_header_data()
        return context
    
    def get_absolute_url(self):
        return f"/dashboard/identity/{self.slug}/"