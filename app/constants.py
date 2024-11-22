import enum

# App Environment
TESTING_ENVIRONMENT = "testing"
PRODUCTION_ENVIRONMENT = "production"
UAT_ENVIRONMENT = "uat"
DEVELOPMENT_ENVIRONMENT = "development"


class SortOrderEnum(enum.Enum):
    asc = "asc"
    desc = "desc"


SMS_DELIVERED_STATUS = [
    "delivered_to_upstream_gateway",
    "delivered_to_recipient",
    "delivered_to_recipient_handset",
    "delivered",
]
