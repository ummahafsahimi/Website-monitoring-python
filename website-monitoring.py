import requests
import smtplib
import os
import paramiko
import linode_api4
import time
import schedule

EMAIL = os.environ.get('EMAIL_ADDRESS')
PASS = os.environ.get('EMAIL_PASSWORD')
LINODE_TOKEN = os.environ.get('LINODE_TOKEN')


def send_email(email_msg):
    print("Sending email...")
    with smtplib.SMTP('smtp.gmail.com', 587) as smtp:
        smtp.ehlo()          # identifies our application with the mail server
        smtp.starttls()      #encrypt the communication between email and python
        smtp.login(EMAIL, PASS)
        message = f"Subject: SITE DOWN\n{email_msg}"
        smtp.sendmail(EMAIL, EMAIL, message)

def restart_container():    #restart the application via SSH, use Paramiko Library
    print("Restarting the container...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname='172.105.4.177', port=22, username='root', key_filename='C:/Users/ummah/.ssh/id_rsa')
    stdin, stdout, stderr = ssh.exec_command('docker start 1de0291a2ede')
    print(stdout.readlines())
    ssh.close()

def restart_server_and_container():    #restart Linode server
    print("Rebooting Linode server.....")
    client = linode_api4.LinodeClient(LINODE_TOKEN)
    nginx_server = client.load(linode_api4.Instance, 88764910)
    nginx_server.reboot()

    while True:
        nginx_server = client.load(linode_api4.Instance, 88764910)
        if nginx_server.status == 'running':
            time.sleep(5)
            restart_container()
            break

def monitor_application():
    try:
        response = requests.get('http://172-105-4-177.ip.linodeusercontent.com:8080/')
        if response.status_code == 200:
            print("App running successfully")

        else:
            print("App running failed! Fix it")
            mssg = f'Application returned {response.status_code}. Restart the application'
            send_email(mssg)
            restart_container()

    except Exception as ex:
        print(f"connection error occurred: {ex}")
        mssg = "Application not accessible"
        send_email(mssg)
        restart_server_and_container()

schedule.every(5).seconds.do(monitor_application)

while True:
    schedule.run_pending()



