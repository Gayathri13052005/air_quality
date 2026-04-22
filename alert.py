import smtplib

def send_email(value, receivers):
    try:
        sender = "gayathrirao.be@gmail.com"
        password = "pnzsxfxhkzozycez"

        if isinstance(receivers, str):
            receivers = [receivers]

        message = f"""Subject: Pollution Alert

ALERT!

PM2.5 Level: {value}

Stay safe and take precautions.
"""

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender, password)

        server.sendmail(sender, receivers, message)
        server.quit()

        return True

    except Exception as e:
        print("Error:", e)
        return False