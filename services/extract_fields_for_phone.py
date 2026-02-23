import re


def extract_ids_from_html(html:str):
    auto_id_pattern = r'autoId"\s*:\s*(\d+)'
    user_id_pattern = r'userId"\s*:\s*(\d+)'
    phone_id_pattern = r'\["phoneId"\s*,\s*"(\d+)"\]'
    match_auto = re.search(auto_id_pattern,html)
    if match_auto is None:
        auto_id = None
    else:
        auto_id = int(match_auto.group(1))
    match_user = re.search(user_id_pattern,html)
    if match_user is None:
        user_id = None
    else:
        user_id = int(match_user.group(1))
    match_phone = re.search(phone_id_pattern, html)
    if match_phone is None:
        phone_id = None
    else:
        phone_id = match_phone.group(1)

    return auto_id,user_id,phone_id