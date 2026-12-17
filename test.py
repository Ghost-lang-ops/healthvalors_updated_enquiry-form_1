import smtplib, ssl

s = smtplib.SMTP("mail.healthvalors.com", 465, timeout=30)
s.starttls(context=ssl.create_default_context())
s.ehlo()
print("CONNECTION OK")
s.quit()
