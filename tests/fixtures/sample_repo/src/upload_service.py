def upload_microphone_test_result(device_id: str, payload: dict):
    iot_record = save_iot_result(device_id, payload)
    testmod_record = save_testmod_result(device_id, payload)
    return {"iot": iot_record, "testmod": testmod_record}


def save_iot_result(device_id: str, payload: dict):
    return f"iot:{device_id}:{payload.get('result', 'unknown')}"


def save_testmod_result(device_id: str, payload: dict):
    return f"testmod:{device_id}:{payload.get('result', 'unknown')}"

# TODO: controlled change placeholder

# TODO: controlled change placeholder

# TODO: controlled change placeholder

# TODO: controlled change placeholder

# TODO: controlled change placeholder

# TODO: controlled change placeholder

# TODO: controlled change placeholder

# TODO: controlled change placeholder

# TODO: controlled change placeholder

# TODO: controlled change placeholder

# TODO: controlled change placeholder
