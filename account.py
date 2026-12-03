import pygame
import sys
import csv
import database
pygame.init()
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 750
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("CET COOPERATIVE STORE")

loginimg = pygame.image.load("login.png").convert()
loginimg = pygame.transform.scale(loginimg, (SCREEN_WIDTH, SCREEN_HEIGHT))
createimg = pygame.image.load("create.png").convert()
createimg = pygame.transform.scale(createimg, (SCREEN_WIDTH, SCREEN_HEIGHT))
accountimg = pygame.image.load("account.png").convert()
accountimg = pygame.transform.scale(accountimg, (SCREEN_WIDTH, SCREEN_HEIGHT))

order = False   # True -> "My Orders" is shown on the account page, False -> "No orders"

font = pygame.font.SysFont("calibri,segoeui,arial", 26)
msg_font = pygame.font.SysFont("calibri,segoeui,arial", 26, bold=True)
TEXT_COLOR = pygame.Color(13, 43, 110)   # navy blue, matches the theme

shop = pygame.Rect(300,285,180,47)
def keyin(event,inp):
    if event.key == pygame.K_BACKSPACE:
        inp = inp[:-1]
    elif event.key == pygame.K_RETURN:
        inp = ""
    else:
        inp += event.unicode
    return inp

def put(surf, x, cy, maxw=9999):
    w = min(surf.get_width(), maxw)
    area = pygame.Rect(surf.get_width()-w, 0, w, surf.get_height())
    screen.blit(surf, (x, cy - surf.get_height()//2), area)

def cursor(surf, x, cy, maxw=9999):
    # blinking text cursor at the end of the text
    if (pygame.time.get_ticks() // 500) % 2 == 0:
        cx = x + min(surf.get_width(), maxw) + 2
        pygame.draw.line(screen, TEXT_COLOR, (cx, cy-12), (cx, cy+12), 2)

def show_msg(text, color, x, cy, center=False, patch=None):
    # message text; x is the left edge, or the centre when center=True
    if patch:
        pygame.draw.rect(screen, (252,253,254), patch)
    surf = msg_font.render(text, True, color)
    left = x - surf.get_width()//2 if center else x
    screen.blit(surf, (left, cy - surf.get_height()//2))

def draw_field(box, text, hint, active, hidden=False, maxw=275):
    # rounded input box with hint, text (or dots) and cursor
    pygame.draw.rect(screen, (252,253,254), box, border_radius=14)
    pygame.draw.rect(screen, (190,212,242), box, 2, border_radius=14)
    if text or active:
        surf = font.render("\u2022"*len(text) if hidden else text, True, TEXT_COLOR)
        put(surf, box.x + 22, box.centery, maxw)
        if active:
            cursor(surf, box.x + 22, box.centery, maxw)
    else:
        hint_surf = font.render(hint, True, (110,125,170))
        screen.blit(hint_surf, (box.x + 22, box.centery - hint_surf.get_height()//2))

def login():
    run = True
    creat = pygame.Rect(810, 550, 540, 55)
    loginbtn = pygame.Rect(810, 426, 540, 55)       # "Log In" button
    forgot_rect = pygame.Rect(1010, 630, 145, 26)   # "Forgot Password?" link
    # white patches that hide the "Email or Phone Number" / "Password" labels
    email_cover = pygame.Rect(876, 274, 460, 32)
    password_cover = pygame.Rect(876, 356, 420, 32)   # stops before the eye icon
    # Input areas are positioned over the email and password boxes in login.png.
    email_rect = pygame.Rect(810, 257, 540, 65)
    password_rect = pygame.Rect(810, 339, 540, 65)

    email = ""
    password = ""
    email_active = False
    password_active = False
    invalid = False   # True -> shows "Invalid email or password"

    while run:
        screen.blit(loginimg, (0, 0))

        # Display the entered email and hide the password characters.
        if email or email_active:
            pygame.draw.rect(screen, (252,253,254), email_cover)
            email_surface = font.render(email, True, TEXT_COLOR)
            put(email_surface, 880, 290, 440)
            if email_active:
                cursor(email_surface, 880, 290, 440)

        if password or password_active:
            pygame.draw.rect(screen, (252,253,254), password_cover)
            hidden_password = "\u2022" * len(password)
            password_surface = font.render(hidden_password, True, TEXT_COLOR)
            put(password_surface, 880, 372, 440)
            if password_active:
                cursor(password_surface, 880, 372, 440)

        if invalid:
            show_msg("Invalid email or password", (200,30,30), 1083, 499, True, pygame.Rect(808,484,551,30))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if email_rect.collidepoint(event.pos):
                    email_active = True
                    password_active = False
                elif password_rect.collidepoint(event.pos):
                    email_active = False
                    password_active = True
                elif creat.collidepoint(event.pos):
                    create()
                elif loginbtn.collidepoint(event.pos):
                    data=database.read()
                    invalid=True
                    for i in data:
                        if i[1]==email and i[4]==password:
                            invalid=False
                            data=i
                            break
                        else:
                            invalid=True
                    if not invalid:
                        myaccount(data)
                elif forgot_rect.collidepoint(event.pos):
                    forgot()
                else:
                    email_active = False
                    password_active = False

            elif event.type == pygame.KEYDOWN:
                if email_active:
                    if event.key == pygame.K_BACKSPACE:
                        email = email[:-1]
                    elif event.key != pygame.K_RETURN:
                        email += event.unicode

                elif password_active:
                    if event.key == pygame.K_BACKSPACE:
                        password = password[:-1]
                    elif event.key != pygame.K_RETURN:
                        password += event.unicode

        pygame.display.flip()

    pygame.quit()
    sys.exit()
        
def myaccount(data):
    print(data)
    run = True
    name_box = pygame.Rect(280, 290, 452, 61)       # box for the user's name
    address_box = pygame.Rect(280, 528, 452, 101)   # box for the user's address
    orders_row = pygame.Rect(800, 184, 557, 77)     # "My Orders" row in account.png
    user_name = data[0]       # fill these later with the logged-in user's details
    user_address =data[2]
    user_email = data[1]
    user_phone = data[3]
    big_font = pygame.font.SysFont("calibri,segoeui,arial", 34, bold=True)
    no_orders = big_font.render("No orders", True, (110,125,170))

    while run:
        screen.blit(accountimg, (0, 0))

        # details go inside the boxes, under their labels
        put(font.render(user_name, True, TEXT_COLOR), 349, 336, 360)
        put(font.render(user_email, True, TEXT_COLOR), 349, 416, 360)
        put(font.render(user_phone, True, TEXT_COLOR), 349, 495, 360)
        put(font.render(user_address[:40], True, TEXT_COLOR), 349, 575, 360)
        put(font.render(user_address[40:80], True, TEXT_COLOR), 349, 603, 360)

        # show "My Orders" only when order is True
        if not order:
            pygame.draw.rect(screen, (250,253,254), orders_row)
            screen.blit(no_orders, (1078 - no_orders.get_width()//2, 222 - no_orders.get_height()//2))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        pygame.display.flip()

    pygame.quit()
    sys.exit()

def forgot():
    import random
    run = True
    big_font = pygame.font.SysFont("calibri,segoeui,arial", 52, bold=True)
    btn_font = pygame.font.SysFont("calibri,segoeui,arial", 28, bold=True)
    email_box = pygame.Rect(808, 257, 322, 63)
    send_btn = pygame.Rect(1146, 257, 213, 63)      # "Send OTP" next to the email box
    otp_box = pygame.Rect(808, 340, 322, 63)        # OTP box just below the email box
    continue_btn = pygame.Rect(808, 452, 322, 56)   # "Continue" -> change password
    back_rect = pygame.Rect(808, 525, 150, 28)      # "Back to Login"
    form_cover = pygame.Rect(780, 120, 620, 590)    # hides the login form in login.png
    title = big_font.render("Forgot Password", True, (13,60,150))
    sub = font.render("Enter your email to get an OTP.", True, (90,105,150))
    send_text = btn_font.render("Send OTP", True, (255,255,255))
    back_text = font.render("Back to Login", True, (32,102,186))
    email = ""
    otp = ""
    email_active = False
    otp_active = False
    otp_sent = False      # True -> shows "OTP sent successfully"
    wrong_otp = False     # True -> shows "The OTP you entered is incorrect"
    no_email = False      # True -> shows "Email does not exist"
    continue_text = btn_font.render("Continue", True, (255,255,255))

    while run:
        screen.blit(loginimg, (0, 0))
        pygame.draw.rect(screen, (252,253,254), form_cover)
        screen.blit(title, (808, 167 - title.get_height()//2))
        screen.blit(sub, (808, 222 - sub.get_height()//2))

        # input boxes
        for box in (email_box, otp_box):
            pygame.draw.rect(screen, (252,253,254), box, border_radius=14)
            pygame.draw.rect(screen, (190,212,242), box, 2, border_radius=14)

        # email text (or the hint while empty)
        if email or email_active:
            email_surface = font.render(email, True, TEXT_COLOR)
            put(email_surface, email_box.x + 22, email_box.centery, 275)
            if email_active:
                cursor(email_surface, email_box.x + 22, email_box.centery, 275)
        else:
            hint = font.render("Enter Email", True, (110,125,170))
            screen.blit(hint, (email_box.x + 22, email_box.centery - hint.get_height()//2))

        # otp text (or the hint while empty)
        if otp or otp_active:
            otp_surface = font.render(otp, True, TEXT_COLOR)
            put(otp_surface, otp_box.x + 22, otp_box.centery, 275)
            if otp_active:
                cursor(otp_surface, otp_box.x + 22, otp_box.centery, 275)
        else:
            hint = font.render("Enter OTP", True, (110,125,170))
            screen.blit(hint, (otp_box.x + 22, otp_box.centery - hint.get_height()//2))

        # Send OTP button
        pygame.draw.rect(screen, (30,100,185), send_btn, border_radius=31)
        screen.blit(send_text, (send_btn.centerx - send_text.get_width()//2,
                                send_btn.centery - send_text.get_height()//2))

        # messages (below the OTP box)
        if otp_sent:
            show_msg("OTP sent successfully", (0,140,60), 808, 428)
        if wrong_otp:
            show_msg("The OTP you entered is incorrect", (200,30,30), 808, 428)
        if no_email:
            show_msg("Email does not exist", (200,30,30), 808, 428)

        # Continue button
        pygame.draw.rect(screen, (30,100,185), continue_btn, border_radius=28)
        screen.blit(continue_text, (continue_btn.centerx - continue_text.get_width()//2,
                                    continue_btn.centery - continue_text.get_height()//2))
        screen.blit(back_text, (back_rect.x, back_rect.centery - back_text.get_height()//2))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if email_box.collidepoint(event.pos):
                    email_active = True
                    otp_active = False
                elif otp_box.collidepoint(event.pos):
                    email_active = False
                    otp_active = True
                elif send_btn.collidepoint(event.pos):
                    data=database.read()
                    no_email=False
                    for i in data:
                        if email==i[1]:
                            send=random.randrange(1000,10000)
                            print(send)
                            otp_sent = True
                    if not otp_sent:
                        no_email=True

                elif continue_btn.collidepoint(event.pos):
                    data=database.read()
                    wrong_otp=False
                    otp_sent=False
                    for i in data:
                        if email==i[1] and int(otp)==send:
                            changepassword(email)
                        else: 
                            wrong_otp1=True
                    if wrong_otp1:
                        wrong_otp=True
                elif back_rect.collidepoint(event.pos):
                    login()
                else:
                    email_active = False
                    otp_active = False

            elif event.type == pygame.KEYDOWN:
                if email_active:
                    if event.key == pygame.K_BACKSPACE:
                        email = email[:-1]
                    elif event.key != pygame.K_RETURN:
                        email += event.unicode

                elif otp_active:
                    if event.key == pygame.K_BACKSPACE:
                        otp = otp[:-1]
                    elif event.key != pygame.K_RETURN:
                        otp += event.unicode

        pygame.display.flip()

    pygame.quit()
    sys.exit()

def changepassword(email):
    run = True
    big_font = pygame.font.SysFont("calibri,segoeui,arial", 52, bold=True)
    btn_font = pygame.font.SysFont("calibri,segoeui,arial", 28, bold=True)
    new_box = pygame.Rect(808, 257, 551, 63)
    confirm_box = pygame.Rect(808, 340, 551, 63)
    change_btn = pygame.Rect(808, 426, 551, 55)
    form_cover = pygame.Rect(780, 120, 620, 590)    # hides the login form in login.png
    title = big_font.render("Change Password", True, (13,60,150))
    sub = font.render("Enter your new password.", True, (90,105,150))
    btn_text = btn_font.render("Change Password", True, (255,255,255))
    new_pw = ""
    confirm_pw = ""
    new_active = False
    confirm_active = False
    fill = False        # True -> shows "Please fill in both fields"
    mismatch = False    # True -> shows "Passwords do not match"
    changed = False     # True -> shows success message, then goes to login

    while run:
        screen.blit(loginimg, (0, 0))
        pygame.draw.rect(screen, (252,253,254), form_cover)
        screen.blit(title, (808, 167 - title.get_height()//2))
        screen.blit(sub, (808, 222 - sub.get_height()//2))

        draw_field(new_box, new_pw, "New Password", new_active, True, 505)
        draw_field(confirm_box, confirm_pw, "Confirm Password", confirm_active, True, 505)

        pygame.draw.rect(screen, (30,100,185), change_btn, border_radius=27)
        screen.blit(btn_text, (change_btn.centerx - btn_text.get_width()//2,
                               change_btn.centery - btn_text.get_height()//2))

        if fill:
            show_msg("Please fill in both fields", (200,30,30), 1083, 507, True)
        if mismatch:
            show_msg("Passwords do not match", (200,30,30), 1083, 507, True)
        if changed:
            show_msg("Password changed successfully", (0,140,60), 1083, 507, True)
            show_msg("Redirecting to login...", (0,140,60), 1083, 540, True)
            pygame.display.flip()
            pygame.time.delay(2000)
            login()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if new_box.collidepoint(event.pos):
                    new_active = True
                    confirm_active = False
                elif confirm_box.collidepoint(event.pos):
                    new_active = False
                    confirm_active = True
                elif change_btn.collidepoint(event.pos):
                    if new_pw == "" or confirm_pw == "":
                        fill = True
                        mismatch = False
                    elif new_pw != confirm_pw:
                        mismatch = True
                        fill = False
                    else:
                        database.update(email,new_pw)
                        fill = False
                        mismatch = False
                        changed = True   # save new_pw to the database here
                else:
                    new_active = False
                    confirm_active = False

            elif event.type == pygame.KEYDOWN:
                if new_active:
                    if event.key == pygame.K_BACKSPACE:
                        new_pw = new_pw[:-1]
                    elif event.key != pygame.K_RETURN:
                        new_pw += event.unicode

                elif confirm_active:
                    if event.key == pygame.K_BACKSPACE:
                        confirm_pw = confirm_pw[:-1]
                    elif event.key != pygame.K_RETURN:
                        confirm_pw += event.unicode

        pygame.display.flip()

    pygame.quit()
    sys.exit()

def create():
   
    outside=False
    count=0
    run=True 
    p=False
    n=False
    e=False
    ad=False
    w=False
    cw=False
    fill=False
    conf=False
    exist=False
    created=False
    name = ""
    name_rect = pygame.Rect(776,230,540,40)
    email = ""
    email_rect = pygame.Rect(1090,298,255,50)
    number = ""
    number_rect = pygame.Rect(776,298,245,50)
    address = ""
    address_rect = pygame.Rect(755,372,580,70)
    password = ""
    password_rect = pygame.Rect(766,474,208,30)
    cpassword = ""
    cpassword_rect = pygame.Rect(1100,474,205,30)
    eye_rect = pygame.Rect(978,473,32,32)
    ceye_rect = pygame.Rect(1309,473,32,32)
    show_pw = False
    show_cpw = False
    msg_bg = pygame.Rect(711,603,643,32)
    acc_rect = pygame.Rect(737,542,600,51)
    login_rect = pygame.Rect(917,645,230,30)   # "Already have an account? Log In"
    fill_surface = msg_font.render("Please fill in every detail", True,(200,30,30))
    conf_surface = msg_font.render("Passwords do not match", True,(200,30,30))
    exist_surface = msg_font.render("Email ID already exists", True,(200,30,30))
    created_surface = msg_font.render("Account created successfully! Redirecting to login...", True,(0,140,60))
    while run:
        screen.blit(createimg, (0, 0))
        name_surface = font.render(name, True, TEXT_COLOR)
        email_surface = font.render(email, True, TEXT_COLOR)
        number_surface = font.render(number, True, TEXT_COLOR)
        address_surface = font.render(address, True, TEXT_COLOR)
        password_surface = font.render(password, True, TEXT_COLOR)
        cpassword_surface = font.render(cpassword, True, TEXT_COLOR)
        
        if e or len(email)!=0 :
            pygame.draw.rect(screen, (252,253,254), email_rect)
        
        if n or len(name)!=0 :
            pygame.draw.rect(screen, (252,253,254), name_rect)

        if p or len(number)!=0 :
            pygame.draw.rect(screen, (252,253,254), number_rect)

        if ad or len(address)!=0 :
            pygame.draw.rect(screen, (252,253,254), address_rect)

        if w or len(password)!=0 :
            pygame.draw.rect(screen, (252,253,254), password_rect)

        if cw or len(cpassword)!=0 :
            pygame.draw.rect(screen, (252,253,254), cpassword_rect)

        #pygame.draw.rect(screen, (0,253,254), cpassword_rect)
        #pygame.draw.rect(screen, (0,253,254), acc_rect)

        if n or e or p or w or ad or cw:
            put(name_surface, 777, 250, 530)
            put(number_surface, 777, 321, 230)
            put(email_surface, 1108, 321, 230)
            # address: wraps to a second line after 44 characters
            put(font.render(address[:44], True, TEXT_COLOR), 777, 391, 550)
            put(font.render(address[44:88], True, TEXT_COLOR), 777, 419, 550)
            # passwords: dots, or the real text when the eye is clicked
            pw_s = font.render(password if show_pw else "\u2022"*len(password), True, TEXT_COLOR)
            cpw_s = font.render(cpassword if show_cpw else "\u2022"*len(cpassword), True, TEXT_COLOR)
            put(pw_s, 777, 489, 200)
            put(cpw_s, 1108, 489, 195)
            # blinking cursor in the active field
            if n:
                cursor(name_surface, 777, 250, 530)
            elif p:
                cursor(number_surface, 777, 321, 230)
            elif e:
                cursor(email_surface, 1108, 321, 230)
            elif ad:
                if len(address) > 44:
                    cursor(font.render(address[44:88], True, TEXT_COLOR), 777, 419, 550)
                else:
                    cursor(font.render(address[:44], True, TEXT_COLOR), 777, 391, 550)
            elif w:
                cursor(pw_s, 777, 489, 200)
            elif cw:
                cursor(cpw_s, 1108, 489, 195)
        # slash over the eye icon while the password is visible
        if show_pw:
            pygame.draw.line(screen, (20,60,150), (984,500), (1004,478), 3)
        if show_cpw:
            pygame.draw.line(screen, (20,60,150), (1315,500), (1335,478), 3)
        # messages (shown between the Create Account button and the Log In link)
        msg = None
        if fill:
            msg = fill_surface
        if conf:
            msg = conf_surface
        if exist:
            msg = exist_surface
        if created:
            msg = created_surface
        if msg:
            pygame.draw.rect(screen, (252,253,254), msg_bg)
            screen.blit(msg, (1032 - msg.get_width()//2, 619 - msg.get_height()//2))
        if created:
            pygame.display.flip()
            pygame.time.delay(2000)
            login()

        pygame.display.flip()
        a,b = pygame.mouse.get_pos()
        
        #print(a,b)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if shop.collidepoint(event.pos):
                    pass
                if name_rect.collidepoint(event.pos):
                    n=True
                    e=False
                    p=False
                    w=False
                    ad=False
                    cw=False
                elif email_rect.collidepoint(event.pos):
                    e=True
                    n=False
                    p=False
                    w=False
                    ad=False
                    cw=False
                elif number_rect.collidepoint(event.pos):
                    p=True
                    e=False
                    n=False
                    w=False
                    ad=False
                    cw=False
                elif address_rect.collidepoint(event.pos):
                    ad=True
                    p=False
                    e=False
                    n=False
                    w=False
                    cw=False
                elif password_rect.collidepoint(event.pos):
                    w=True
                    ad=False
                    p=False
                    e=False
                    n=False
                    cw=False
                elif cpassword_rect.collidepoint(event.pos):
                    cw=True
                    w=False
                    ad=False
                    p=False
                    e=False
                    n=False
                elif eye_rect.collidepoint(event.pos):
                    show_pw = not show_pw
                elif ceye_rect.collidepoint(event.pos):
                    show_cpw = not show_cpw
                elif login_rect.collidepoint(event.pos):
                    login()
                elif acc_rect.collidepoint(event.pos):
                    user_info=database.read()
                    if len(name)==0 or len(password)==0 or len(address)==0 or len(cpassword)==0 or len(email)==0 or len(number)==0:
                        fill=True
                    elif password!=cpassword:
                        conf=True
                        fill=False
                    elif password==cpassword:
                        exist=False
                        fill=False
                        conf=False
                        for i in user_info:
                            if i[1]==email:
                                exist=True
                                break
                            
                        if not exist:
                            data=(name,email,address,str(number),password)
                            database.insert(data)
                            created=True
                            
                            
                else:
                    if len(email)==0:
                        e=False
                    if len(name)==0:
                        n=False
                    if len(number)==0:
                        p=False
                    if len(address)==0:
                        ad=False
                    if len(password)==0:
                        w=False
                    if len(cpassword)==0:
                        cw=False
                    outside=True

            if event.type == pygame.KEYDOWN and n:  
                name=keyin(event,name)

            elif event.type == pygame.KEYDOWN and e:  
                email=keyin(event,email)

            elif event.type == pygame.KEYDOWN and p:  
                number=keyin(event,number)

            elif event.type == pygame.KEYDOWN and ad:  
                address=keyin(event,address)

            elif event.type == pygame.KEYDOWN and w:  
                password=keyin(event,password)

            elif event.type == pygame.KEYDOWN and cw:  
                cpassword=keyin(event,cpassword)
                                
        
        pygame.display.flip()

    pygame.quit()
    sys.exit()