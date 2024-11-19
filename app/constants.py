import enum

# App Environment
TESTING_ENVIRONMENT = "testing"
PRODUCTION_ENVIRONMENT = "production"
UAT_ENVIRONMENT = "uat"
DEVELOPMENT_ENVIRONMENT = "development"


class RegularExpression(enum.Enum):
    phone_number = r"(((02)[034567]|(05)[0345679])\d{7}$)|((\+233)((2)[034567]|(5)[0345679])\d{7}$)"  # noqa
    placeholder = r"^(\d|\w)+$"


class SortOrderEnum(enum.Enum):
    asc = "asc"
    desc = "desc"


SINGLE_SMS_TRACKER = "tracked_sms_records"
DELIVERY_TRACKER = "tracked_delivery_records"
PROVIDER_TRACKER = "tracked_provider_records"

SMS_CHARACTER_LIMIT = 160 * 4
SMS_REQUEST_BATCH_SIZE = 50000
SMS_TASK_BATCH_SIZE = 1000
