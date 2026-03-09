import base64
import os
import bcrypt
from rest_framework.authentication import BaseAuthentication, get_authorization_header, exceptions, binascii

from apps.ai.utils.exception_utils import ExceptionUtils

class CustomBasicAuth(BaseAuthentication):
    def authenticate(self, request):
        auth = get_authorization_header(request).split()

        if not auth or auth[0].lower() != b'basic':
            return None

        if len(auth) == 1:
            msg = 'Invalid basic header. No credentials provided.'
            raise exceptions.AuthenticationFailed(msg)
        elif len(auth) > 2:
            msg = 'Invalid basic header. Credentials string should not contain spaces.'
            raise exceptions.AuthenticationFailed(msg)

        try:
            try:
                auth_decoded = base64.b64decode(auth[1]).decode('utf-8')
            except UnicodeDecodeError:
                auth_decoded = base64.b64decode(auth[1]).decode('latin-1')
            auth_parts = auth_decoded.partition(':')
        except (TypeError, UnicodeDecodeError, binascii.Error):
            ExceptionUtils.log_exception(e)
            msg = 'Invalid basic header. Credentials not correctly base64 encoded.'
            raise exceptions.AuthenticationFailed(msg)

        username, password = auth_parts[0], auth_parts[2]
        
        is_password_correct = bcrypt.checkpw(password.encode('utf-8'), os.getenv('SECRET_SALT').encode('utf-8'))
        if not is_password_correct:
            msg = 'Invalid username/password.'
            raise exceptions.AuthenticationFailed(msg)

        return (username, None)