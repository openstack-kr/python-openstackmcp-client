from django.urls import re_path

from myplugin.content.mypanel import views
from myplugin.api.mcp_client import MCPChatView

urlpatterns = [
    re_path(r'^$', views.IndexView.as_view(), name='index'),
    re_path(r'^chat/$', MCPChatView.as_view(), name='chat'),
]