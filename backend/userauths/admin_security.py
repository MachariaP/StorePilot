"""Protection for the admin: a limit on attempts, and a code from an authenticator app (TOTP, RFC 6238)."""
import base64
import hashlib
import hmac
import re
import struct
import time

from django.conf import settings
from django.contrib import admin
from django.contrib.auth import logout
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme, urlencode
from django.views.decorators.cache import never_cache
from rest_framework.throttling import SimpleRateThrottle

from .models import SecondFactor

SESSION_KEY = 'second_factor'
TOO_MANY = 'Too many attempts. Wait an hour, then try again.'


class LoginRate(SimpleRateThrottle):
    scope = 'admin_login'

    def get_cache_key(self, request, view):
        return f'{self.scope}:{self.get_ident(request)}'


class CodeRate(SimpleRateThrottle):
    scope = 'admin_code'

    def get_cache_key(self, request, view):
        return f'{self.scope}:{request.user.pk}'  # changing address does not buy more guesses


def totp(secret, step):
    digest = hmac.new(base64.b32decode(secret), struct.pack('>Q', step), hashlib.sha1).digest()
    start = digest[-1] & 15
    number = int.from_bytes(digest[start:start + 4], 'big') & 0x7fffffff
    return f'{number % 10 ** 6:06}'


def accept(factor, code, now=None):
    """True once for each valid code. One step either side allows for a phone's clock."""
    if not re.fullmatch(r'[0-9]{6}', code):
        return False
    step = int((now or time.time()) // 30)
    for candidate in (step - 1, step, step + 1):
        if hmac.compare_digest(totp(factor.secret, candidate), code):
            return bool(SecondFactor.objects.filter(pk=factor.pk, last_step__lt=candidate)
                        .update(last_step=candidate))
    return False


def passed(request):
    factor = SecondFactor.objects.filter(user=request.user.pk).first()
    if factor:
        return request.session.get(SESSION_KEY) == factor.pk
    return not settings.ADMIN_2FA_REQUIRED


def is_staff(request):
    return request.user.is_active and request.user.is_staff


def has_permission(request):
    return is_staff(request) and passed(request)


def _next(request):
    target = request.POST.get('next') or request.GET.get('next', '')
    if url_has_allowed_host_and_scheme(target, {request.get_host()}, require_https=request.is_secure()):
        return target
    return reverse('admin:index')


@never_cache
def login(request):
    if request.method == 'POST' and not LoginRate().allow_request(request, None):
        return HttpResponse(TOO_MANY, status=429)
    if is_staff(request) and not passed(request):
        return redirect(f"{reverse('second-factor')}?{urlencode({'next': _next(request)})}")
    return admin.site.login(request)


@never_cache
def second_factor(request):
    if request.method == 'POST' and 'logout' in request.POST:
        logout(request)
        return redirect('admin:login')
    if not is_staff(request):
        return redirect('admin:login')
    if passed(request):
        return redirect(_next(request))
    factor = SecondFactor.objects.filter(user=request.user).first()
    error, status = None, 200
    if request.method == 'POST' and factor:
        if not CodeRate().allow_request(request, None):
            error, status = TOO_MANY, 429
        elif accept(factor, request.POST.get('code', '').strip()):
            request.session.cycle_key()
            request.session[SESSION_KEY] = factor.pk
            return redirect(_next(request))
        else:
            error = 'That code is not right, or has already been used.'
    return render(request, 'second_factor.html',
                  {'factor': factor, 'error': error, 'next': _next(request)}, status=status)
