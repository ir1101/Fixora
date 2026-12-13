# RSMS user manual

Repair Shop Management System, Increment 1. Version 1.0, 13 December 2026. Written by Aruhi Sharma (WBS 7.4) for the people who work in the shop: the owner, the front desk and the technicians.

RSMS keeps every repair job in one place. The front desk takes in a device and prints a receipt; technicians move the job on as they work; anyone can find a job when a customer calls. This version does not yet do quotes, parts, bills or messages to customers: keep doing those the way the shop does now.

## 1. Before you start

RSMS runs on one PC in the shop. Other PCs and staff phones open it in a web browser over the shop's Wi-Fi; nothing goes over the internet.

**Installing (once, by the owner or whoever sets up the PC).** Install Python 3.10 or later, then in a command window:

```
cd prototype
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
flask --app rsms set-password owner
waitress-serve --listen=0.0.0.0:8080 --call rsms:create_app
```

The fifth line asks for the owner's password (8 to 128 characters). The last line starts RSMS; leave that window open while the shop is open. Before starting, set `RSMS_SECRET_KEY` to a long random phrase, so that staff stay logged in when the PC restarts.

**Opening RSMS.** On the shop PC go to `http://localhost:8080`. On a phone or another PC, use the shop PC's address on the Wi-Fi instead of `localhost`, for example `http://192.168.1.20:8080`. Add it to the phone's home screen to open it in one tap.

## 2. Logging in

![Log in page](img/01-login.png)

Figure 1: Log in.

Type your username and password and press **Log in**. The username can be typed in capitals or small letters. If either is wrong, RSMS says "Wrong username or password." without saying which, so that nobody can guess usernames.

You stay logged in for 12 hours. Press **Log out** at the top right when you leave a shared PC. To change your own password, press **Password** at the top.

What each role can do:

| Task | Front desk | Technician | Owner |
| --- | --- | --- | --- |
| See the job board and job pages, search | Yes | Yes | Yes |
| Take in a device (new job) and print the receipt | Yes | No | Yes |
| Assign a technician | Yes | No | Yes |
| Update a job's status | Yes | Yes | Yes |
| Staff accounts and shop settings | No | No | Yes |

## 3. The job board

![Job board](img/02-job-board.png)

Figure 2: The job board, with one late job.

The job board is the first page after logging in. It lists every open job, with the job promised soonest at the top. A red bar and a **Late** mark show a job whose promised date has passed. Each row shows the customer's phone number; on a phone, tap it to call.

- **Late** and **Due today** show only those jobs, with their counts on the buttons.
- **Job number or phone** finds a job by its number (for example RS-2026-0001, in capitals or not) or by 4 or more digits of the customer's phone number. A full job number opens the job straight away.
- **Status** and **Technician** narrow the list. Closed jobs are hidden unless you tick **Show closed**.

## 4. Taking in a device

Press **New job**.

![New job page after Find](img/03-new-job-returning.png)

Figure 3: A returning customer found by phone number.

1. Type the customer's mobile number and press **Find**. If the customer has been before, RSMS shows their name and how many jobs they have had, and lists their earlier devices under **Earlier device**. Choose the device if it is the same one; you then do not need to type the brand and model again.
2. For a new customer, type the name. The email is optional.
3. For a new device, choose the type and type the brand and model. The serial or IMEI number is optional but helps if the phone is ever disputed.
4. Type the fault in the customer's words. Under **Condition at intake**, note the screen, body, buttons, camera, any liquid damage, whether it powers on, and any SIM, case or charger left with it.
5. Choose the promised date, or press **Today**, **Tomorrow** or **+3 days**. It can be up to 90 days ahead.
6. Choose a technician now if you know who will do it, or leave it for later.
7. Press **Save and print receipt**.

Fields marked * must be filled in. If something is wrong, RSMS says what beside the field and keeps everything else you typed.

**Never write an unlock code, PIN or password anywhere.** RSMS refuses text that looks like one. Ask the customer to remove the lock, or to unlock the phone when the technician calls.

## 5. The receipt

![Job receipt](img/04-receipt.png)

Figure 4: The receipt, ready to print.

The receipt opens after saving. Press **Print receipt** and give it to the customer; they bring it back to collect the device. It shows the shop's details, the job number, the device and its condition, the fault, the promised date, the diagnosis charge if the device cannot be repaired, and the privacy notice. To print it again later, open the job and press **Print receipt**.

## 6. Working on a job

Open a job from the board by its job number.

![Job page](img/05-job-page.png)

Figure 5: A job page, with the technician and status panels and the history.

**Assigning a technician (front desk or owner).** Under **Technician**, choose a name and press **Assign**. The list shows how many open jobs each technician already has. A job can be given to another technician until it reaches Testing.

**Updating the status.** Under **Update status**, **Move to** offers only the statuses the job can go to next, so a stage cannot be skipped. Choose one, add a note if useful and press **Save status**. Every change is recorded in the **Status history** with who made it and when, and cannot be changed afterwards.

- To start diagnosis, the job needs a technician. The front desk or owner can choose one in the same step.
- A note is required when a job fails its test and goes back to repair, and when a device is returned unrepaired: say which test failed, or why.
- If someone else changed the job after you opened the page, RSMS refuses your change and asks you to reload the page, so that nobody's change is lost.

The statuses are: Received, Diagnosing, Quote sent, Awaiting parts, In repair, Testing, Ready for pickup, Returned unrepaired and Closed.

## 7. On a phone

![Job board on a phone](img/06-board-phone-technician.png)

Figure 6: A technician's own jobs on a phone.

Every page works on a phone. Technicians can choose their own name under **Technician** to see only their jobs, open a job and update its status at the bench.

## 8. For the owner: staff and settings

![Staff list](img/07-staff.png)

Figure 7: Staff accounts.

**Staff** lists every account. Press **Add staff** to create one, with a username of 3 to 30 letters or digits and a first password, which the person can change later. Open an account to change the role or skills, set a new password for someone who has forgotten theirs, or untick **Can log in** for someone who has left; their name stays on the jobs they worked on. The shop always keeps at least one active owner.

![Shop settings](img/08-settings.png)

Figure 8: Shop settings.

**Settings** holds the shop's name, address and phone number, printed on every receipt, and the diagnosis charge for a device that cannot be repaired (enter 0 for no charge).

## 9. Backing up

Back up every evening before closing. In a command window on the shop PC, in the `prototype` folder:

```
flask --app rsms backup --to E:\rsms-backups
```

Use the USB drive's letter in place of `E:`. RSMS copies the database and the settings to files named with the date and time. Keep the USB drive away from the PC.

To restore after a failure: stop RSMS, copy the newest backup over `instance\rsms.sqlite` (and the settings backup over `instance\settings.json`), then start RSMS again. Try a restore on another PC once a month, so that you know it works.

## 10. Messages and what to do

| Message | What it means | What to do |
| --- | --- | --- |
| Wrong username or password. | The username or the password is wrong, or the account is not active | Check Caps Lock and try again; ask the owner to reset the password |
| Your session has ended. Please log in again. | You logged in more than 12 hours ago | Log in again |
| This form has expired. Go back, reload the page and try again. | The page was open too long or from an old tab | Go back, reload, and enter the change again |
| Another staff member has just changed this job. Check its status and try again. | Someone updated the job after you opened it | Reload the page, check the new status, then make your change if it is still needed |
| A job cannot move from ... to ... | That move is not allowed by the job's stages | Choose one of the statuses offered |
| Assign a technician before diagnosing starts. | The job has no technician | Ask the front desk or owner to assign one, or choose one if you are the front desk |
| A note is required for this move. | Rework and returns need a reason | Write the reason in the note |
| Enter a 10-digit Indian mobile number starting with 6, 7, 8 or 9. | The phone number is not a valid Indian mobile number | Type the 10 digits; +91, a leading 0, spaces and dashes are fine |
| Not allowed: Your role does not allow this page. | Your role cannot use that page | Ask the owner |
