import re
import pandas as pd


def preprocess(data):
    pattern = r'\d{2}/\d{2}/\d{2},\s\d{1,2}:\d{2}\s?[ap]m\s-\s([^:]+):\s(.+)'
    import re

    data = data
    data = data.replace('\u202f', '').replace('\u200e', '')
    pattern = r'\d{2}/\d{2}/\d{2},\s\d{1,2}:\d{2}(?:\s?[ap]m)?\s-\s([^:]+):\s(.*?)(?=\n\d{2}/\d{2}/\d{2},\s\d{1,2}:\d{2}|\Z)'
    matches = re.findall(pattern, data, flags=re.DOTALL)
    results = [f"{name}: {msg.strip()}" for name, msg in matches]

    import re
    from datetime import datetime

    data = data
    data = data.replace('\u202f', '').replace('\u200e', '')
    pattern = r'(\d{2}/\d{2}/(?:\d{2}|\d{4})),\s(\d{1,2}:\d{2})(\s?[ap]m)?\s-'

    def convert(match):
        date_part = match.group(1)
        time_part = match.group(2)
        am_pm = match.group(3) or ''

        # Combine and convert to 24-hour
        try:
            dt_str = f"{date_part} {time_part}{am_pm.strip()}"
            dt = datetime.strptime(dt_str, "%d/%m/%y %I:%M%p") if len(date_part) == 8 else datetime.strptime(dt_str,
                                                                                                             "%d/%m/%Y %H:%M")
            return f"{dt.strftime('%d/%m/%Y, %H:%M')} -"
        except ValueError:
            return match.group(0)  # fallback if something's odd

    cleaned_datetimes = [convert(m) for m in re.finditer(pattern, data)]

    # Remove special Unicode chars

    import re

    data = data

    # Remove special Unicode chars
    data = data.replace('\u202f', '').replace('\u200e', '')

    # Pattern to match complete messages (multiline friendly)
    pattern = r'(\d{2}/\d{2}/\d{2},\s\d{1,2}:\d{2}(?:\s?[ap]m)?\s-\s[^:]+:\s(?:.*?))(?:\n(?=\d{2}/\d{2}/\d{2},)|$)'

    # Match all message blocks
    raw_messages = re.findall(pattern, data, flags=re.DOTALL)

    # Extract name and message text
    final_messages = []
    for entry in raw_messages:
        match = re.search(r'\d{2}/\d{2}/\d{2},\s\d{1,2}:\d{2}(?:\s?[ap]m)?\s-\s([^:]+):\s(.*)', entry, flags=re.DOTALL)
        if match:
            name, message = match.groups()
            final_messages.append(f"{name.strip()}: {message.strip()}")

    print("Length of final_messages:", len(final_messages))
    print("Length of cleaned_datetimes:", len(cleaned_datetimes))

    min_len = min(len(final_messages), len(cleaned_datetimes))
    final_messages = final_messages[:min_len]
    cleaned_datetimes = cleaned_datetimes[:min_len]

    df = pd.DataFrame({"user_message": final_messages, "message_date": cleaned_datetimes})

    df["message_date"] = pd.to_datetime(df["message_date"], format="%d/%m/%Y, %H:%M -")

    df.rename(columns={"message_date": "date"}, inplace=True)

    users = []
    messages = []
    for message in df["user_message"]:

        entry = re.split("([\w\W]+?):\s", message)
        if entry[1:]:
            users.append(entry[1])
            messages.append(entry[2])
        else:
            users.append("group_notification")
            messages.append(entry[0])

    df["users"] = users
    df["message"] = messages
    df.drop(columns=["user_message"], inplace=True)

    df["only_date"] = df["date"].dt.date
    df["year"] = df["date"].dt.year
    df["month_num"] = df["date"].dt.month
    df["month"] = df["date"].dt.month_name()
    df["day"] = df["date"].dt.day
    df["day_name"] = df["date"].dt.day_name()
    df["hour"] = df["date"].dt.hour
    df["minute"] = df["date"].dt.minute
    df["secons"] = df["date"].dt.second

    period = []
    for hour in df[["day_name", "hour"]]["hour"]:
        if hour == 23:

            period.append(str(hour) + "-" + str("00"))
        elif hour == 0:
            period.append(str("00") + "-" + str(hour + 1))
        else:
            period.append(str(hour) + "-" + str(hour + 1))

    df["period"] = period

    return df