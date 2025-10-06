import smtplib
import pandas as pd
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
import time
import random
from tqdm import tqdm

# ===== Email login details (hardcoded) =====
EMAIL_ADDRESS = "#####"
EMAIL_PASSWORD = "#####"  # <-- replace with your actual password
SMTP_SERVER = "webmail.sadqainenterprises.pk"  # usually works for cPanel
SMTP_PORT = 587  # TLS port (try 465 if using SSL)

# ===== Load recipient emails from CSV =====
df = pd.read_csv("recipients.csv")
recipients = df["Email Address"].dropna().tolist()

# ===== Email content =====
subject = "######"

html_body = """\
#####
"""

# ===== Send emails with progress bar =====
sent_count = 0
failed_count = 0
failed_emails = []

print(f"📧 Starting to send emails to {len(recipients)} recipients...")

try:
    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)

    # Create progress bar
    with tqdm(total=len(recipients), desc="Sending emails", unit="email") as pbar:
        for recipient in recipients:
            try:
                msg = MIMEMultipart("related")
                msg["From"] = EMAIL_ADDRESS
                msg["To"] = recipient
                msg["Subject"] = subject

                # Alternative for plain text fallback
                alternative = MIMEMultipart("alternative")
                msg.attach(alternative)
                alternative.attach(MIMEText("Please view this email in HTML format.", "plain"))
                alternative.attach(MIMEText(html_body, "html"))

                # Attach logo inline
                with open("image005.png", "rb") as img_file:
                    img = MIMEImage(img_file.read())
                    img.add_header("Content-ID", "<company_logo>")
                    img.add_header("Content-Disposition", "inline", filename="image005.png")
                    msg.attach(img)

                server.send_message(msg)
                sent_count += 1

                # Update progress bar description with current stats
                pbar.set_description(f"Sent: {sent_count}, Failed: {failed_count}")
                pbar.update(1)

                # Add random delay to avoid spam detection
                delay = random.randint(5, 15)
                time.sleep(delay)

            except Exception as e:
                failed_count += 1
                failed_emails.append({"email": recipient, "error": str(e)})
                pbar.set_description(f"Sent: {sent_count}, Failed: {failed_count}")
                pbar.update(1)
                print(f"❌ Failed to send to {recipient}: {e}")

    server.quit()

    # Final summary
    print(f"\n📊 FINAL SUMMARY:")
    print(f"✅ Successfully sent: {sent_count} emails")
    print(f"❌ Failed to send: {failed_count} emails")
    print(f"📈 Success rate: {(sent_count / (sent_count + failed_count) * 100):.1f}%")

    if failed_emails:
        print(f"\n❌ Failed email addresses:")
        for failed in failed_emails:
            print(f"   - {failed['email']}: {failed['error']}")

except Exception as e:
    print(f"❌ Server connection error: {e}")
    print(f"📊 Emails sent before error: {sent_count}")