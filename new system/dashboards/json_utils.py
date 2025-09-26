"""
Custom JSONEncoder to handle Decimal types
"""
from decimal import Decimal
import json
from django.core.serializers.json import DjangoJSONEncoder

class DecimalEncoder(DjangoJSONEncoder):
    """
    Custom JSON encoder that properly handles Decimal values by converting them to strings.
    This prevents InvalidOperation errors when serializing large decimal values.
    """
    def default(self, obj):
        if isinstance(obj, Decimal):
            return str(obj)
        return super().default(obj)

def decimal_safe_dumps(data):
    """
    Safely serialize data containing Decimal values to JSON
    """
    return json.dumps(data, cls=DecimalEncoder)