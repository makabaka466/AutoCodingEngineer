from src.upload_service import upload_microphone_test_result


def post_microphone_result():
    payload = {"result": "pass", "source": "upload"}
    return upload_microphone_test_result("device-001", payload)
