from rest_framework.exceptions import APIException


class PaymentError(APIException):
    status_code = 502
    default_detail = 'The payment service could not be reached. Try again shortly.'


class PaymentsOff(APIException):
    status_code = 503
    default_detail = 'Card payments are not set up yet.'
