import logging

from django.conf import settings
from django.core.mail import EmailMessage
from django.db import DatabaseError, connection
from django.http import HttpResponse, JsonResponse
from django.utils.html import escape
from rest_framework import generics, serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from store.models import Category, Product
from vendor.models import Vendor

logger = logging.getLogger(__name__)


class ContactSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    message = serializers.CharField(max_length=3000)


class ContactAPIView(generics.GenericAPIView):
    """Email the site owner. The visitor's address is only used for the reply."""

    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = ContactSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'contact'

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not settings.CONTACT_EMAIL:
            return Response({'detail': 'The contact form is not set up yet.'}, status=503)
        data = serializer.validated_data
        EmailMessage('StorePilot contact form', f"From: {data['name']} <{data['email']}>\n\n{data['message']}",
                     to=[settings.CONTACT_EMAIL], reply_to=[data['email']]).send()
        return Response({'message': 'Thank you. We have your message.'})


def sitemap(request):
    """The website's public addresses, for search engines."""
    paths = ['/', '/products', '/sell', '/help', '/about', '/contact']
    paths += [f'/detail/{slug}' for slug in Product.on_sale().values_list('slug', flat=True)]
    paths += [f'/category/{slug}' for slug in Category.objects.filter(active=True).values_list('slug', flat=True)]
    paths += [f'/shop/{slug}' for slug in Vendor.objects.filter(active=True).values_list('slug', flat=True)]
    urls = ''.join(f'<url><loc>{escape(settings.FRONTEND_URL + path)}</loc></url>' for path in paths)
    return HttpResponse('<?xml version="1.0" encoding="UTF-8"?>'
                        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
                        content_type='application/xml')


def health(request):
    """For the host and uptime monitors: is the app running and can it reach its database?"""
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
    except DatabaseError:
        logger.exception('Health check cannot reach the database')
        return JsonResponse({'status': 'database unavailable'}, status=503)
    return JsonResponse({'status': 'ok'})
