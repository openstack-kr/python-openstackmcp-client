from django.conf import settings

# 기본 헤더 템플릿을 커스텀 템플릿으로 오버라이드
TEMPLATE_OVERRIDES = {
    'header/_header.html': 'mypanel/_header.html',
}

# Django 템플릿 설정에 추가
if hasattr(settings, 'TEMPLATES'):
    for template in settings.TEMPLATES:
        if 'DIRS' in template:
            template['DIRS'].append('/Users/bsj/workspace/openstack/myplugin/myplugin/content/mypanel/templates')