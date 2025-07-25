import uuid


class DeliveryTestData:
    @property
    def existing_delivery(self):
        return {
            "id": "27d616dc-ae3c-4c7f-9e48-f9128b9c8e66",
            "user_id": "83fec2a3-a0d7-4b7f-9c0f-caead7425dab",
            "sms_id": "50fdd282-9eb8-496b-861d-c9f8ed58abfd",
            "batch_id": "ee123f55-6d21-4bd3-a207-070b0a2ea14d",
            "recipient": "+233247049596",
            "route": "npontu",
            "status": "successful",
            "message_id": "d84b54abe09db4868bc90a",
            "message_ack_date": None,
            "message_status": "successful",
            "message_status_date": None,
            "is_final_status": False,
            "delivery_duration_sec": None,
            "error": None,
            "comment": "1 sms sent!",
            "created_by": "27d616dc-ae3c-4c7f-9e48-f9128b9c8e66",
            "updated_by": "27d616dc-ae3c-4c7f-9e48-f9128b9c8e66",
        }

    @property
    def existing_report(self):
        return {
            "id": "89ff5774-2f25-4b8d-80be-684b15144134",
            "user_id": "89ff5774-2f25-4b8d-80be-684b15144134",
            "sms_id": "50fdd282-9eb8-496b-861d-c9f8ed58abfd",
            "batch_id": "ee123f55-6d21-4bd3-a207-070b0a2ea14d",
            "success_count": 1,
            "failure_count": 0,
            "created_by": "27d616dc-ae3c-4c7f-9e48-f9128b9c8e66",
            "updated_by": "27d616dc-ae3c-4c7f-9e48-f9128b9c8e66",
        }

    @property
    def existing_status(self):
        return {
            "id": "53a9c4f0-0790-4e02-91e9-abb7e6c5d4ee",
            "sms_id": "88447efb-1dc6-47ba-a816-2fe34f3c02b0",
            "batch_id": "39a59e35-bdf4-4d43-8c3d-373ab78392d7",
            "report_id": self.existing_delivery.get("id"),
            "previous_status": None,
            "current_status": "accepted",
            "status_date": "2024-11-19T03:45:10Z",
            "status_detail": None,
            "created_by": "27d616dc-ae3c-4c7f-9e48-f9128b9c8e66",
            "updated_by": "27d616dc-ae3c-4c7f-9e48-f9128b9c8e66",
        }

    @property
    def recipient_report(self):
        return {
            "user_id": "83fec2a3-a0d7-4b7f-9c0f-caead7425dab",
            "sms_id": "b7ff8031-74ae-41f9-9e25-2c43a95064cd",
            "total_recipients": 2,
            "batch_id": "71a926ef-0396-4a54-9503-e527a6b5d423",
            "route": "wirepick",
            "webhook_url": "https",
            "responses": [
                {
                    "recipient": "+233247049596",
                    "status": "successful",
                    "status_date": "2024-11-19 16:27:29.908495",
                    "message_id": "d84b54abe09db4868bc90a",
                    "message_ack_date": "2024-11-19 04:27:33",
                    "message_status": "accepted",
                    "message_status_date": "2024-11-19 04:27:33",
                    "comment": None,
                    "error": None,
                    "final_status": False,
                },
                {
                    "recipient": "+233531022563",
                    "status": "successful",
                    "status_date": "2024-11-19 16:27:29.908537",
                    "message_id": "fe4d7897c5e66b4546e7cf",
                    "message_ack_date": "2024-11-19 04:27:33",
                    "message_status": "accepted",
                    "message_status_date": "2024-11-19 04:27:33",
                    "comment": None,
                    "error": None,
                    "final_status": False,
                },
            ],
        }

    @property
    def existing_callback(self):
        return {
            "id": "c7ff5eaf-fc78-4658-946d-84b9a25b5999",
            "sms_id": "50fdd282-9eb8-496b-861d-c9f8ed58abfd",
            "url": "http://localhost:8002/sms/",
            "status_code": 404,
            "is_successful": False,
            "retry_count": 0,
            "error": None,
            "comment": None,
            "created_by": "27d616dc-ae3c-4c7f-9e48-f9128b9c8e66",
            "updated_by": "27d616dc-ae3c-4c7f-9e48-f9128b9c8e66",
        }

    @property
    def add_callback(self):
        return {
            "callback_id": str(uuid.uuid4()),
            "sms_id": "50fdd282-9eb8-496b-861d-c9f8ed58abfd",
            "url": "http://localhost:8002/sms/",
            "status": 404,
            "is_successful": False,
            "retry_count": 0,
            "error": None,
            "comment": None,
            "user_id": "27d616dc-ae3c-4c7f-9e48-f9128b9c8e66",
        }

    def status_report(self, msg_id="d84b54abe09db4868bc90a"):
        return {
            "status": "successful",
            "message_id": msg_id,
            "message_status": "accepted",
            "message_status_date": "2024-11-19 04:27:33",
            "final_status": True,
        }
