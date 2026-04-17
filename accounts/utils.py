import random
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from django.utils.html import strip_tags
from django.template.loader import render_to_string
from django.conf import settings
from decouple import config

logger = logging.getLogger('accounts')

def generate_otp():
    """Generates a secure 6-digit OTP."""
    # Using SystemRandom for cryptographically secure random numbers
    return str(random.SystemRandom().randint(100000, 999999))

def send_otp_email(user, otp):
    """Sends OTP via email using custom SMTP."""
    try:
        fromaddr = "kycofficialindia@gmail.com"
        toaddr = user.email
       
        # instance of MIMEMultipart 
        msg = MIMEMultipart() 
      
        # storing the senders email address   
        msg['From'] = fromaddr 
      
        # storing the receivers email address  
        msg['To'] = toaddr 
      
        # storing the subject  
        msg['Subject'] = " KANALYTICS VERIFICATION CODE"
      
        # string to store the body of the mail 
        body = f"Your OTP for verification is: {otp}"
      
        # attach the body with the msg instance 
        msg.attach(MIMEText(body, 'plain')) 
      
        # creates SMTP session 
        s = smtplib.SMTP('smtp.gmail.com', 587) 
      
        # start TLS for security 
        s.starttls() 
      
        # Authentication 
        s.login(fromaddr, "ynlnfxmpwvtxolst") 
      
        # Converts the Multipart msg into a string 
        text = msg.as_string() 
      
        # sending the mail 
        s.sendmail(fromaddr, toaddr, text) 
      
        # terminating the session 
        s.quit()
        logger.info(f"OTP email sent to {user.email}")
    except Exception as e:
        logger.error(f"Failed to send OTP to {user.email}: {str(e)}")
