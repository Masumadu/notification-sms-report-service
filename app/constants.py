# import enum
#
# # App Environment
# TESTING_ENVIRONMENT = "testing"
# PRODUCTION_ENVIRONMENT = "production"
# UAT_ENVIRONMENT = "uat"
# DEVELOPMENT_ENVIRONMENT = "development"
#
# KAFKA_RECOVERY_QUEUE = "kafka_recovery"
#
#
# class SortOrderEnum(enum.Enum):
#     asc = "asc"
#     desc = "desc"
#
#
# SMS_DELIVERED_STATUS = [
#     "delivered_to_upstream_gateway",
#     "delivered_to_recipient",
#     "delivered_to_recipient_handset",
#     "delivered",
# ]
#
# SMS_DISPATCH_FEEDBACK = "SMS_DISPATCH_FEEDBACK"
#
#
# class FeedbackStatusEnum(enum.Enum):
#     wrong_number_format = "wrong_number_format"
#     delivered = "delivered"
#     server_error = "server_error"
#     not_delivered = "not_delivered"
#     sent = "sent"
#     rejected = "rejected"
#
#
# class SmsStatusEnum(enum.Enum):
#     successful = "successful"
#     failed = "failed"
